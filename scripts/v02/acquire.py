"""Archive only NEW official sources for v0.2; existing snapshots are immutable."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib, json, re, urllib.parse, requests
ROOT=Path(__file__).resolve().parents[2]
RAW=ROOT/'data/raw/v02'
RAW.mkdir(parents=True,exist_ok=True)
MANIFEST=RAW/'manifest.json'
manifest=json.loads(MANIFEST.read_text(encoding='utf-8')) if MANIFEST.exists() else []
session=requests.Session()
session.headers['User-Agent']='AixRecyclingResearch/0.2 (local reproducible academic analysis)'

def fetch(name,url,role,license_note):
    target=RAW/name
    found=next((x for x in manifest if x['file']==name),None)
    if target.exists() and found:
        assert hashlib.sha256(target.read_bytes()).hexdigest()==found['sha256']
        print('Reuse',name,flush=True);return target
    assert not target.exists(),f'Untracked existing file: {target}'
    print('Download',name,url,flush=True)
    with session.get(url,timeout=(20,180),stream=True) as response:
        response.raise_for_status()
        temporary=target.with_suffix(target.suffix+'.part')
        h=hashlib.sha256();size=0
        with temporary.open('wb') as output:
            for chunk in response.iter_content(1024*1024):
                output.write(chunk);h.update(chunk);size+=len(chunk)
        temporary.replace(target)
        manifest.append(dict(file=name,url=url,final_url=response.url,role=role,
            license_note=license_note,downloaded_utc=datetime.now(timezone.utc).isoformat(),
            bytes=size,sha256=h.hexdigest(),last_modified=response.headers.get('Last-Modified')))
        MANIFEST.write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
    return target

def main():
    page='https://www.insee.fr/fr/statistiques/8735162?sommaire=8735243'
    html=fetch('insee_200m_page.html',page,'Filosofi 2021 200m official download page','INSEE public statistical data; preserve attribution and methodological restrictions').read_text(encoding='utf-8')
    links=[urllib.parse.urljoin(page,x) for x in re.findall(r'href=[\"\']([^\"\']+)[\"\']',html)]
    candidates=[u for u in links if u.lower().endswith('.zip') and 'csv' in u.lower()]
    assert len(candidates)==1,candidates
    fetch('filosofi2021_200m_csv.zip',candidates[0],'Fiscal population 2021; no claim of census population','INSEE statistical data; attribution required')
    fetch('filosofi2021_documentation.pdf','https://www.insee.fr/fr/statistiques/fichier/8735106/documentation_donnees-carroyees_filosofi2021.pdf','Population scope, student bias, imputation, source CRS','INSEE documentation; local research copy')
    fetch('ban_13.csv.gz','https://adresse.data.gouv.fr/data/ban/adresses/latest/csv/adresses-13.csv.gz','Address inspection origins; NOT residential household counts','BAN Licence Ouverte 2.0; preserve attribution')
    fetch('ban_documentation.html','https://doc.adresse.data.gouv.fr/docs/documentation-generale/utiliser-la-base-adresse-nationale/les-fichiers-de-la-base-adresse-nationale','BAN schema and coordinate meaning','Official documentation; local research copy')
    fetch('amp_service.html','https://dechets.ampmetropole.fr/particuliers/je-trie-je-recycle/je-trie-en-borne-de-tri/','Document home collection coexistence with drop-off points','AMP compiled inventory licence remains unresolved')
    fetch('amp_rpqs_2024.pdf','https://plui.ampmetropole.fr/assets/documents/PLUi_CT2_5_2B_RPQS_DECHETS_2024.pdf','Annual service report; commune-level tonnage and collection modalities','Local research copy; not a licence for compiled PAV redistribution')
    fetch('literature_berglund_2022.html','https://www.frontiersin.org/journals/sustainable-cities/articles/10.3389/frsc.2022.875811/full','Primary paper: observational recycling behaviour','Author/publisher article; attribution and applicable reuse terms')
    fetch('literature_li_2020.pdf','https://cris.brighton.ac.uk/ws/portalfiles/portal/15237219/WM_2020_Li_Distance_is_a_barrier_to_recycling.pdf','Primary paper: institutional accepted manuscript','Local research copy; not packaged for redistribution')

if __name__=='__main__':main()
