import csv
import math
import sys
import tempfile

from aetherstats.gallery import load_example
from aetherstats.sdk import analyze, create_project


def main(path):
    with tempfile.TemporaryDirectory() as temp:
        project=create_project(temp)
        examples={name:analyze(project,load_example(project,name)).values for name in ['EX01','EX05','EX06','EX07','EX08','EX09']}
        fisher=analyze(project,{'method':'inference.fisher','parameters':{'counts':[[10,20],[20,10]]}}).values
        actual={'R05_p':examples['EX05']['p'],'R06_p':examples['EX06']['p'],'R07_p':examples['EX07']['p'],
                'R08_fisher_p':fisher['p'],'R09_p':examples['EX08']['p'],
                'R11_intercept':examples['EX09']['coefficients'][0]['estimate'],
                'R11_slope':examples['EX09']['coefficients'][1]['estimate'],'R02_sf8':examples['EX01']['sf'][1]}
        with open(path,newline='',encoding='utf-8') as f:rows=list(csv.DictReader(f))
        assert set(actual)=={r['fixture'] for r in rows}
        for row in rows:
            assert row['oracle'].startswith('R version')
            assert math.isclose(actual[row['fixture']],float(row['value']),rel_tol=1e-10,abs_tol=0),row
        print('Independent R references: PASS',rows[0]['oracle'])


if __name__=='__main__':main(sys.argv[1])
