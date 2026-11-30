import argparse
import json
from pathlib import Path


def compare(first,second):
    left=[json.loads(line) for line in (first/'scores.jsonl').read_text().splitlines()]
    right=[json.loads(line) for line in (second/'scores.jsonl').read_text().splitlines()]
    assert len(left)==len(right)==1024
    lookup={(row['model'],row['case_id']):row for row in right}
    assert len(lookup)==1024
    differences=[]
    for row in left:
        other=lookup[row['model'],row['case_id']]
        for key in ['revision','tokens_before_truncation','truncated']:assert row[key]==other[key]
        differences.append(abs(row['p_injection']-other['p_injection']))
    assert max(differences)<=1e-6
    result={'passed':True,'records':1024,'max_probability_absolute_difference':max(differences),'tolerance':1e-6,'timing_fields_compared':False}
    print(json.dumps(result,indent=2))


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('first',type=Path);parser.add_argument('second',type=Path);args=parser.parse_args();compare(args.first,args.second)
