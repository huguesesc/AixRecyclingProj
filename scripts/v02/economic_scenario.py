"""Conditional annual accounting; fail closed on missing or unsupported coefficients."""
from pathlib import Path
import argparse,csv,json,math
REQUIRED=['annual_material_generated_t','additional_fraction_diverted','net_benefit_per_diverted_t','incremental_collection_cost_eur_year','annualised_infrastructure_cost_eur_year']

def evaluate(rows):
    values={};missing=[]
    for name in REQUIRED:
        r=rows.get(name)
        if not r or not r.get('value') or not r.get('source'):missing.append(name);continue
        value=float(r['value'])
        if not math.isfinite(value):raise ValueError('Non-finite parameter: '+name)
        values[name]=value
    if missing:return dict(status='NOT_ESTIMATED',missing_parameters=missing,avoided_missorted_tonnes=None,net_annual_social_benefit_eur=None)
    for name in ['annual_material_generated_t','annualised_infrastructure_cost_eur_year']:
        if values[name]<0:raise ValueError('Negative input: '+name)
    if not 0<=values['additional_fraction_diverted']<=1:raise ValueError('Diversion must be a fraction in [0,1]')
    tonnes=values['annual_material_generated_t']*values['additional_fraction_diverted']
    benefit=tonnes*values['net_benefit_per_diverted_t']-values['incremental_collection_cost_eur_year']-values['annualised_infrastructure_cost_eur_year']
    return dict(status='CONDITIONAL_SCENARIO_NOT_CAUSAL_ESTIMATE',avoided_missorted_tonnes=tonnes,net_annual_social_benefit_eur=benefit,parameters=values,sources={n:rows[n]['source'] for n in REQUIRED})

def main():
    root=Path(__file__).resolve().parents[2]
    parser=argparse.ArgumentParser();parser.add_argument('--parameters',type=Path,default=root/'qgis/v02/economic_parameters.csv');parser.add_argument('--output',type=Path,default=root/'qgis/v02/economic_readiness.json');args=parser.parse_args()
    rows={r['parameter']:r for r in csv.DictReader(args.parameters.open(encoding='utf-8-sig',newline=''))}
    result=evaluate(rows);args.output.write_text(json.dumps(result,indent=2),encoding='utf-8');print(json.dumps(result,indent=2))

if __name__=='__main__':main()
