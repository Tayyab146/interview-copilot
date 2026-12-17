"""Session-only speaker matching for two people sharing an audio source."""
import os
from pathlib import Path
import tempfile
from urllib.request import urlretrieve
import numpy as np

MIC = 'Microphone only'
SYSTEM = 'Teams / playback'
BOTH = 'Combined'
SPLIT = 'Separate sources'
UNKNOWN = 'Unknown'
MODES = (SYSTEM, MIC, BOTH, SPLIT)
MODEL = '3dspeaker_speech_campplus_sv_en_voxceleb_16k.onnx'
URL = 'https://github.com/k2-fsa/sherpa-onnx/releases/download/speaker-recongition-models/' + MODEL

def load():
    import sherpa_onnx as so
    folder = Path.home()/'.cache'/'interview-copilot'
    folder.mkdir(parents=True,exist_ok=True)
    path = folder/MODEL
    if not path.exists():
        with tempfile.NamedTemporaryFile(dir=folder,delete=False) as f:
            temp = Path(f.name)
        try:
            urlretrieve(URL,temp)
            if temp.stat().st_size < 1000000:
                raise ValueError('Incomplete model')
            os.replace(temp,path)
        finally:
            temp.unlink(missing_ok=True)
    config = so.SpeakerEmbeddingExtractorConfig(model=str(path),num_threads=2)
    return so.SpeakerEmbeddingExtractor(config)

def devices(p, mode):
    result = []
    if mode != MIC:
        result.append(('Interviewer',p.get_default_wasapi_loopback()))
    if mode != SYSTEM:
        result.append(('Candidate',p.get_default_input_device_info()))
    return result

class Matcher:
    def __init__(self, extractor):
        self.extractor = extractor
        self.reference = None

    def vector(self, samples, rate):
        stream = self.extractor.create_stream()
        stream.accept_waveform(rate,samples)
        stream.input_finished()
        if not self.extractor.is_ready(stream):
            return None
        v = np.asarray(self.extractor.compute(stream))
        length = np.linalg.norm(v)
        return v/length if np.isfinite(length) and length > 0 else None

    def route(self, source, data, rate, threshold):
        label = self.identify(data, rate, threshold)
        # Playback defaults to interviewer only after enrollment. Keep mic uncertainty.
        if source == 'Interviewer' and label == UNKNOWN:
            return 'Interviewer'
        return label

    def identify(self, data, rate, threshold):
        # Remove quiet blocks before estimating voiced duration.
        x = np.frombuffer(data,dtype='<i2').astype(np.float32)
        size = rate//20
        blocks = x.reshape(-1,size)
        x = blocks[np.mean(blocks**2,axis=1)>=threshold**2].flatten()/32768
        if self.reference is None:
            if len(x)>=3*rate:
                self.reference = self.vector(x,rate)
            return None
        if len(x)<rate:
            return UNKNOWN
        # Require agreement across long turns, rejecting likely speaker changes.
        labels = set()
        for part in np.array_split(x,max(1,len(x)//(2*rate))):
            v = self.vector(part,rate)
            if v is None:
                return UNKNOWN
            score = float(v @ self.reference)
            labels.add('Candidate' if score>=.50 else 'Interviewer' if score<=.20 else UNKNOWN)
        return labels.pop() if len(labels)==1 else UNKNOWN
