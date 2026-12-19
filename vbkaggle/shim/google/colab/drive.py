import os
def mount(path='/content/drive', force_remount=False, **k):
    print('drive: local copy at', path + '/MyDrive', '(synced by the build workflow)')
    return os.path.isdir(path + '/MyDrive')
def flush_and_unmount(**k):
    pass
