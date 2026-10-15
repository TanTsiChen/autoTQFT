"""Render complete flagship evidence tables from the saved exact JSON."""
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"results"


def esc(x):
    table={'\\':r'\textbackslash{}','_':r'\_','&':r'\&','%':r'\%','#':r'\#',
           '{':r'\{','}':r'\}','$':r'\$','^':r'\textasciicircum{}','~':r'\textasciitilde{}'}
    s=''.join(table.get(c,c) for c in str(x))
    for p in [',','(',')','=']:s=s.replace(p,p+r'\allowbreak{}')
    return s


def main():
    rows=json.loads((OUT/"thermal_evidence.json").read_text())
    lines=[r'\begingroup\footnotesize',
           r'\begin{longtable}{>{\raggedright\arraybackslash}p{.29\linewidth}ccc>{\raggedright\arraybackslash}p{.34\linewidth}}',
           r'\toprule Input & $\xi^8$ & $\ell_{\rm ab}$ & $\dim A;\ |P|$ & Exact witness / exclusion\\\midrule\endhead']
    for r in rows:
        if r['status'].startswith('PASS'):
            proof=' [center theorem]' if r['status']=='PASS_THEOREM_CERTIFICATE' else ''
            lines.append(esc(r['case'])+' & '+str(r['xi_power8'])+' & '+str(r['predicted_min_layers'])+' & '+str(r['witness_algebra_dimension'])+'; '+str(r['pointed_child_dimension'])+' & '+esc(r['witness']+proof)+r'\\')
        else:lines.append(esc(r['case'])+r' & -- & -- & -- & Outside: '+esc(r['reason'])+r'\\')
    lines += [r'\bottomrule\end{longtable}\endgroup']
    (OUT/"thermal_table.tex").write_text('\n'.join(lines)+'\n')
    coverage=json.loads((OUT/"coverage.json").read_text())
    counts={s:sum(r['status']==s for r in rows) for s in sorted({r['status'] for r in rows})}
    (OUT/"counts.tex").write_text(
        '\\newcommand{\\CorpusCount}{'+str(coverage['category_invariant_fixtures'])+'}\n'+
        '\\newcommand{\\OperationCount}{'+str(coverage['operation_fixtures'])+'}\n'+
        '\\newcommand{\\PassCount}{'+str(counts.get('PASS',0))+'}\n'+
        '\\newcommand{\\TheoremCount}{'+str(counts.get('PASS_THEOREM_CERTIFICATE',0))+'}\n'+
        '\\newcommand{\\ExcludedCount}{'+str(counts.get('OUTSIDE_HYPOTHESIS',0))+'}\n')
    print('Wrote complete thermal evidence table:',len(rows),'rows')


if __name__=='__main__':main()
