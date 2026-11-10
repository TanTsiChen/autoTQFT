"""Propose computational certificates from actual N/F/R, with explicit bounds.

Category acceptance is not performed here. Receiving uses
verification.category_braid on the original complete bytes, rederives every
requested action, and checks the certificate independently of these output flags.
"""
from autotqft.backends.category_braid import derive
from autotqft.search.braid_capability import explore as explore_local


def explore(raw, request, *, max_projective_elements=256, environment=None, deadline=None, progress=None):
    data=derive(raw,request,environment=environment,deadline=deadline,progress=progress)
    certificate={'rule':'braiding_only_from_complete_category','sectors':[],'global_rule':None}
    for row in data['sectors']:
        candidate=None
        if row['status']=='derived':
            candidate=explore_local(row['representation'],max_projective_elements=max_projective_elements,
                                    progress=progress)['certificate']
        certificate['sectors'].append({'anyon':row['anyon'],'total':row['total'],'certificate':candidate})
    if data['properties']['metric']['outcome']=='PROVED':
        if data['fibonacci_objects']:
            certificate.update(global_rule='fibonacci_subcategory',anyon=data['fibonacci_objects'][0]['anyon'])
        elif data['pointed']:
            certificate['global_rule']='pointed_obstruction'
    return {'certificate':certificate,'derivation':data,'category_validity':'not_checked_by_proposer',
            'search_limit':max_projective_elements}


def main(argv=None):
    import argparse,json
    from pathlib import Path
    from autotqft.evidence.exact_json import loads_source_json
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('category',type=Path);p.add_argument('request',type=Path)
    p.add_argument('--max-projective-elements',type=int,default=256)
    args=p.parse_args(argv)
    result=explore(args.category.read_bytes(),loads_source_json(args.request.read_bytes()),
                   max_projective_elements=args.max_projective_elements)
    print(json.dumps(result,indent=2))


if __name__=='__main__':
    main()
