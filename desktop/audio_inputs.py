"""Open only the capture devices selected for this session."""
import sys
import voices


class AudioSetupError(RuntimeError):
    pass


def mac_inputs(sd, mode, stack):
    selected = []
    if mode != voices.MIC:
        devices = sd.query_devices()
        loop = next((i for i, d in enumerate(devices)
                     if d['name'].strip().lower() == 'blackhole 2ch'
                     and d['max_input_channels'] >= 2), None)
        if loop is None:
            raise AudioSetupError('Install BlackHole 2ch and route call playback to it, or select Microphone only.')
        selected.append(('Interviewer', devices[loop], 2))
    if mode != voices.SYSTEM:
        mic = sd.query_devices(kind='input')
        if 'blackhole' in mic['name'].lower():
            raise AudioSetupError('Choose a physical microphone in System Settings → Sound → Input.')
        selected.append(('Candidate', mic, 1))
    sources = []
    for role, device, channels in selected:
        rate = int(device['default_samplerate'])
        stream = stack.enter_context(sd.RawInputStream(
            device=device['index'], samplerate=rate, channels=channels,
            dtype='int16', blocksize=rate//20))
        sources.append((stream, role, rate, channels))
    return sources


def open_inputs(mode, stack):
    if sys.platform == 'darwin':
        import sounddevice as sd
        try:
            return mac_inputs(sd, mode, stack)
        except (sd.PortAudioError, ValueError, OSError) as err:
            raise AudioSetupError('Check Mac microphone permissions and audio devices. '+str(err)) from err
    import pyaudiowpatch as pa
    p = stack.enter_context(pa.PyAudio())
    sources = []
    for role, d in voices.devices(p, mode):
        rate, channels = int(d['defaultSampleRate']), int(d['maxInputChannels'])
        stream = p.open(format=pa.paInt16, channels=channels, rate=rate, input=True,
                        input_device_index=d['index'], frames_per_buffer=rate//20)
        stack.callback(stream.close)
        sources.append((stream, role, rate, channels))
    return sources


def read_block(stream, frames, channels):
    if sys.platform == 'darwin':
        raw, _ = stream.read(frames)
        if channels == 2:
            import numpy as np
            stereo = np.frombuffer(raw, dtype='<i2').reshape(-1, 2)
            return stereo.mean(axis=1).astype('<i2').tobytes()
        return bytes(raw)
    raw = stream.read(frames, exception_on_overflow=False)
    return memoryview(raw).cast('h')[::channels].tobytes() if channels > 1 else raw
