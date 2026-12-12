"""Pure supplemental audit decisions for the fixed reviewed Task Manager driver.

Not a general Python sandbox. Caller supplies a container-side canonicalizer.
Never installs an audit hook or touches the filesystem on import.
"""


def check_event(event, args, root, canonical):
    def inside(path):
        if type(path) not in (str, bytes):
            raise PermissionError('File descriptors/non-path values are not permitted')
        resolved=canonical(path)
        if type(resolved) is not str or not (resolved==root or resolved.startswith(root+'/')):
            raise PermissionError('Filesystem access outside test environment')
    def no_dirfd(value):
        if value is not None and not (type(value) is int and value==-1):
            raise PermissionError('Directory descriptors are not permitted')
    if event=='open':
        if len(args)!=3:raise PermissionError('Incomplete open evidence')
        inside(args[0])
    elif event in ('os.rename','os.replace'):
        if len(args)!=4:raise PermissionError('Incomplete rename evidence')
        inside(args[0]);inside(args[1]);no_dirfd(args[2]);no_dirfd(args[3])
    elif event in ('os.remove','os.rmdir'):
        if len(args)!=2:raise PermissionError('Incomplete removal evidence')
        inside(args[0]);no_dirfd(args[1])
    elif event=='os.mkdir':
        if len(args)!=3:raise PermissionError('Incomplete mkdir evidence')
        inside(args[0]);no_dirfd(args[2])
    elif event in ('os.listdir','os.scandir','tempfile.mkstemp','tempfile.mkdtemp'):
        if len(args)!=1:raise PermissionError('Incomplete path evidence')
        inside(args[0])
    elif event.startswith(('os.','socket.','subprocess.','ctypes.','shutil.')):
        raise PermissionError('Unsupported process/network/filesystem operation')
