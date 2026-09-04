from __future__ import annotations
import hashlib, json, os, shutil
from datetime import datetime, timezone

STATE_SCHEMA_VERSION = 2
STATE_FILES = ('opportunity_history.json','source_learning_history.json','tom_calibration_state.json')

def _utc(): return datetime.now(timezone.utc).isoformat()

def file_sha256(path):
    if not path or not os.path.exists(path): return None
    h=hashlib.sha256()
    with open(path,'rb') as f:
        for chunk in iter(lambda:f.read(65536),b''): h.update(chunk)
    return h.hexdigest()

def atomic_json(path,data):
    os.makedirs(os.path.dirname(path),exist_ok=True)
    tmp=path+'.tmp'
    with open(tmp,'w',encoding='utf-8') as f: json.dump(data,f,indent=2)
    os.replace(tmp,path)

def backup_file(path, backup_dir):
    if not os.path.exists(path): return None
    os.makedirs(backup_dir,exist_ok=True)
    stamp=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    target=os.path.join(backup_dir,f'{os.path.basename(path)}.{stamp}.bak')
    shutil.copy2(path,target)
    return target

def _valid_json(path):
    try:
        with open(path,encoding='utf-8') as f: return isinstance(json.load(f),dict)
    except Exception: return False

def initialize_state(runtime_dir, root, import_dir=None, calibration_path=None):
    os.makedirs(runtime_dir,exist_ok=True)
    backups=os.path.join(runtime_dir,'backups'); os.makedirs(backups,exist_ok=True)
    migrated=[]; warnings=[]
    candidates=[]
    if import_dir: candidates.append(import_dir)
    legacy=os.path.join(root,'data','memory')
    if os.path.abspath(legacy)!=os.path.abspath(runtime_dir): candidates.append(legacy)
    for name in STATE_FILES[:2]:
        dest=os.path.join(runtime_dir,name)
        if os.path.exists(dest):
            if not _valid_json(dest):
                backup_file(dest,backups); warnings.append(f'Invalid {name} preserved as backup; clean state will be used.')
                try: os.remove(dest)
                except OSError: pass
            continue
        for folder in candidates:
            src=os.path.join(folder,name)
            if os.path.exists(src) and _valid_json(src):
                shutil.copy2(src,dest); migrated.append({'file':name,'from':src}); break
    calibration_state=os.path.join(runtime_dir,'tom_calibration_state.json')
    if calibration_path and os.path.exists(calibration_path):
        current_hash=file_sha256(calibration_path)
        old={}
        if os.path.exists(calibration_state) and _valid_json(calibration_state):
            with open(calibration_state,encoding='utf-8') as f: old=json.load(f)
        if old.get('profile_sha256')!=current_hash:
            if old: backup_file(calibration_state,backups)
            atomic_json(calibration_state,{
                'schema_version':STATE_SCHEMA_VERSION,'updated_utc':_utc(),
                'profile_sha256':current_hash,'profile_source':'config/tom_judgment_profile.json',
                'note':'Tracks calibration version only; it does not invent or overwrite Tom feedback.'
            })
    manifest={
        'schema_version':STATE_SCHEMA_VERSION,'initialized_utc':_utc(),
        'runtime_dir':os.path.abspath(runtime_dir),'migrated':migrated,'warnings':warnings,
        'durability':'persistent when PSI_RUNTIME_DIR points to durable storage',
    }
    atomic_json(os.path.join(runtime_dir,'state_manifest.json'),manifest)
    return manifest

def state_status(runtime_dir):
    def runs(name):
        path=os.path.join(runtime_dir,name)
        try:
            with open(path,encoding='utf-8') as f: return len((json.load(f) or {}).get('runs') or [])
        except Exception: return 0
    manifest_path=os.path.join(runtime_dir,'state_manifest.json')
    manifest={}
    try:
        with open(manifest_path,encoding='utf-8') as f: manifest=json.load(f)
    except Exception: pass
    return {'schema_version':manifest.get('schema_version',STATE_SCHEMA_VERSION),'runtime_dir':os.path.abspath(runtime_dir),
            'opportunity_runs':runs('opportunity_history.json'),'source_learning_runs':runs('source_learning_history.json'),
            'calibration_tracked':os.path.exists(os.path.join(runtime_dir,'tom_calibration_state.json')),
            'warnings':manifest.get('warnings',[]),'migrated':manifest.get('migrated',[])}
