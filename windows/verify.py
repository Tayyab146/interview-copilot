"""Check the actual x64 file-writing calls after ELF to PE conversion."""
import sys
import subprocess
import re

path, count = sys.argv[1:]
symbols = subprocess.check_output(['nm',path], text=True)
target = re.search(r'^([0-9a-f]+) [Tt] save$', symbols, re.M)
if not target:
    sys.exit('Missing save function')
code = subprocess.check_output(['objdump','-d','--no-show-raw-insn',path],text=True)
calls = re.findall(r'movabs\s+\$0x([0-9a-f]+),%rax\s*\n\s*[0-9a-f]+:\s+call\s+\*%rax',code)
addresses = [int(addr,16) for addr in calls]
if 0 in addresses or addresses.count(int(target[1],16)) != int(count):
    sys.exit('Invalid file extraction call target or count')
print('Verified extraction calls:', count)
