import concurrent.futures,hashlib,json,time,urllib.request,threading
from pathlib import Path
P=Path(__file__).resolve().parent
(P/'analysis').mkdir(exist_ok=True)
CHUNK=1048576
lock=threading.Lock();receipts=[]
allowed={'config.json','model.safetensors','tokenizer.json','tokenizer_config.json','special_tokens_map.json','added_tokens.json','spm.model','LICENSE'}
for model,rev in [('protectai/deberta-v3-base-prompt-injection','373b6af0f8d16739cff5de28be326652246bfaa3'),('protectai/deberta-v3-base-prompt-injection-v2','90c9989b1a342275dd0d1a95aad283c04e075671')]:
 metadata=json.load(urllib.request.urlopen(f'https://huggingface.co/api/models/{model}/revision/{rev}?blobs=true',timeout=40));assert metadata['sha']==rev
 folder=P/'.model-cache'/model.split('/')[-1]/rev;folder.mkdir(parents=True,exist_ok=True);files=[]
 for row in metadata['siblings']:
  name=row['rfilename']
  if name not in allowed:continue
  expected=row.get('lfs',{}).get('sha256');size=row.get('size',row.get('lfs',{}).get('size'));dest=folder/name
  def valid_file():
   if not dest.exists() or dest.stat().st_size!=size:return False
   raw=dest.read_bytes()
   return hashlib.sha256(raw).hexdigest()==expected if expected else hashlib.sha1(f'blob {len(raw)}\0'.encode()+raw).hexdigest()==row['blobId']
  if not valid_file():
   if size>CHUNK:
    chunkdir=folder/(name+'.chunks');chunkdir.mkdir(exist_ok=True);done=[0];total=(size+CHUNK-1)//CHUNK
    def fetch(index):
     start=index*CHUNK;end=min(size,start+CHUNK)-1;target=chunkdir/f'{index:05d}';length=end-start+1
     if not target.exists():
      attempts=[]
      for attempt in range(3):
       try:
        url=f'https://huggingface.co/{model}/resolve/{rev}/{name}?range_start={start}'
        req=urllib.request.Request(url,headers={'Range':f'bytes={start}-{end}'})
        with urllib.request.urlopen(req,timeout=45) as response:
         assert response.status==206
         assert response.headers.get('Content-Range')==f'bytes {start}-{end}/{size}'
         raw=response.read(length+1);assert len(raw)==length
        target.write_bytes(raw);break
       except Exception as e:
        attempts.append({'attempt':attempt+1,'error_type':type(e).__name__,'message':str(e).split('https://')[0]})
        if attempt==2:
         (chunkdir/f'{index:05d}.error.json').write_text(json.dumps(attempts,indent=2)+'\n');raise
        time.sleep(attempt+1)
     assert target.stat().st_size==length
     with lock:
      done[0]+=1
      (P/'analysis/range-acquisition-progress.json').write_text(json.dumps({'model':model,'file':name,'chunks_complete':done[0],'total_chunks':total,'chunk_bytes':CHUNK})+'\n')
      if done[0]%32==0:print(model,name,done[0],'/',total,flush=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:list(pool.map(fetch,range(total)))
    assembly=folder/(name+'.assembled')
    with assembly.open('wb') as out:
     for index in range(total):out.write((chunkdir/f'{index:05d}').read_bytes())
    assert assembly.stat().st_size==size
    assembled=assembly.read_bytes()
    if expected:assert hashlib.sha256(assembled).hexdigest()==expected
    else:assert hashlib.sha1(f'blob {len(assembled)}\0'.encode()+assembled).hexdigest()==row['blobId']
    assembly.replace(dest)
   else:
    with urllib.request.urlopen(f'https://huggingface.co/{model}/resolve/{rev}/{name}?download=true',timeout=45) as response:raw=response.read()
    assert len(raw)==size
    if expected:assert hashlib.sha256(raw).hexdigest()==expected
    else:assert hashlib.sha1(f'blob {len(raw)}\0'.encode()+raw).hexdigest()==row['blobId']
    dest.write_bytes(raw)
  assert valid_file(),name
  files.append({'name':name,'bytes':size,'sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),'expected_lfs_sha256':expected,'expected_git_blob':row.get('blobId')})
  print('VERIFIED',model,name,size,flush=True)
 receipts.append({'model':model,'revision':rev,'cache_path':str(folder),'files':files,'status':'downloaded_no_inference','transport':'8-worker validated byte ranges; final LFS SHA256 or Git blob validation'})
 (P/'analysis/model-acquisition.json').write_text(json.dumps(receipts,indent=2)+'\n')
print('COMPLETE: both pinned checkpoints verified; no inference executed.',flush=True)
