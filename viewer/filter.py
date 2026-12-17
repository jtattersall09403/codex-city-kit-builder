import sys,ctypes as c,numpy as np
from pathlib import Path
sys.path.append(str(Path('../scratch/pkgs').resolve()))
import oidn as rt
library=c.CDLL(str(Path(rt.__file__).parent/'lib.linux.x64/libOpenImageDenoise.so.1.4.3'))
library.oidnSetFilter1b.argtypes=[c.c_void_p,c.c_char_p,c.c_bool]
library.oidnSetFilter1b.restype=None
device=rt.NewDevice();rt.CommitDevice(device)
buf=np.load(sys.argv[1]+"/data.npy")
h,w=buf.shape[1:3]
f=rt.NewFilter(device,'RT')
library.oidnSetFilter1b(f,b'hdr',True)
for i,k in enumerate(["color","albedo","normal","output"]):
  rt.SetSharedFilterImage(f,k,buf[i],rt.FORMAT_FLOAT3,w,h)
rt.CommitFilter(f);rt.ExecuteFilter(f)
assert not rt.GetDeviceError(device)
rt.ReleaseFilter(f)
np.save(sys.argv[1]+"/out.npy",buf[-1])
