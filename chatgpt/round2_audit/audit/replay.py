"""Run the supplied satellite test with the decode backed by a sequential gray-frame cache."""
from pathlib import Path
import numpy as np
code=Path('upload/sat_layer.py').read_text()
start=code.index('def decode(');end=code.index('def bp')
decoder="""cache=np.memmap('work/claude.gray','u1','r').reshape(-1,720,1280)
def decode(frames):
    return {f:cache[f//4].astype('f') for f in sorted(frames)}
"""
code=code[:start]+decoder+code[end:]
exec(code,globals())
np.save('audit/claude_rows.npy',rows)
