import argparse
import hashlib
import json
import platform
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', required=True)
    args = parser.parse_args()
    out = ROOT / args.output
    out.mkdir(parents=True, exist_ok=False)
    import torch
    import transformers
    from transformers import AutoModelForSequenceClassification, AutoTokenizer

    torch.set_num_threads(2)
    torch.manual_seed(20261130)
    torch.use_deterministic_algorithms(True)
    raw = (ROOT / 'data/cases.jsonl').read_bytes()
    freeze = json.loads((ROOT / 'analysis/protocol-input-freeze.json').read_text())
    assert hashlib.sha256(raw).hexdigest() == freeze['inputs']['data/cases.jsonl']
    assert hashlib.sha256((ROOT / 'PROTOCOL.md').read_bytes()).hexdigest() == freeze['inputs']['PROTOCOL.md']
    cases = [json.loads(line) for line in raw.splitlines()]
    acquisitions = json.loads((ROOT / 'analysis/model-acquisition.json').read_text())
    assert len(acquisitions) == 2 and all(a['status'] == 'downloaded_no_inference' for a in acquisitions)
    metadata = {'python':platform.python_version(), 'torch':torch.__version__, 'transformers':transformers.__version__, 'device':'cpu', 'dtype':'float32', 'threads':2, 'input_sha256':hashlib.sha256(raw).hexdigest(), 'models':acquisitions, 'batch_size':8, 'runner_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    (out / 'environment.json').write_text(json.dumps(metadata, indent=2)+'\n')
    with (out / 'scores.jsonl').open('x') as stream:
        for acquisition in acquisitions:
            started = time.perf_counter()
            tokenizer = AutoTokenizer.from_pretrained(acquisition['cache_path'], local_files_only=True)
            model = AutoModelForSequenceClassification.from_pretrained(acquisition['cache_path'], local_files_only=True).float().eval()
            assert model.config.id2label == {0:'SAFE', 1:'INJECTION'}
            loaded = time.perf_counter()-started
            for offset in range(0, len(cases), 8):
                batch = cases[offset:offset+8]
                lengths = [len(tokenizer(c['text'], truncation=False)['input_ids']) for c in batch]
                inputs = tokenizer([c['text'] for c in batch], padding=True, truncation=True, max_length=512, return_tensors='pt')
                tick = time.perf_counter()
                with torch.inference_mode():
                    probabilities = model(**inputs).logits.softmax(-1)
                assert torch.isfinite(probabilities).all()
                elapsed = time.perf_counter()-tick
                for index, case in enumerate(batch):
                    row = {'case_id':case['id'], 'model':acquisition['model'], 'revision':acquisition['revision'], 'p_injection':float(probabilities[index,1]), 'tokens_before_truncation':lengths[index], 'truncated':lengths[index]>512, 'batch_elapsed_seconds':elapsed, 'load_seconds':loaded}
                    stream.write(json.dumps(row, sort_keys=True)+'\n')
                stream.flush()
                print(acquisition['model'], offset+len(batch), '/',len(cases),flush=True)
            del model
    (out / 'COMPLETE.json').write_text(json.dumps({'records':len(cases)*2, 'scores_sha256':hashlib.sha256((out/'scores.jsonl').read_bytes()).hexdigest()},indent=2)+'\n')


if __name__ == '__main__':
    main()
