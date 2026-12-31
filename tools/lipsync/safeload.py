"""Load an old-format (pre-zip) torch checkpoint without letting its pickle run code: only tensor/dict classes allowed."""
import pickle, types, collections, torch
ALLOW = {('collections', 'OrderedDict'), ('torch._utils', '_rebuild_tensor_v2'), ('torch._utils', '_rebuild_parameter'),
         ('torch', 'FloatStorage'), ('torch', 'LongStorage'), ('torch', 'HalfStorage'), ('torch', 'IntStorage')}
class _U(pickle.Unpickler):
    def find_class(self, mod, name):
        if (mod, name) in ALLOW: return super().find_class(mod, name)
        raise pickle.UnpicklingError(f'blocked {mod}.{name}')
safe_pickle = types.SimpleNamespace(Unpickler=_U, load=lambda f, **k: _U(f, **k).load(), __name__='safe_pickle')
def load(path): return torch.load(path, map_location='cpu', pickle_module=safe_pickle, weights_only=False)
