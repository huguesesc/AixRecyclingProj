"""Independent static previews from the delivered GeoPackage (not a QGIS render)."""
from pathlib import Path
import os,json
HERE=Path(__file__).resolve().parent
os.environ['MPLCONFIGDIR']=str(HERE/'qa/mpl_cache')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PatchCollection,LineCollection
from matplotlib.patches import PathPatch,Patch,Rectangle
from matplotlib.path import Path as MPath
from matplotlib.lines import Line2D
import fiona
from shapely.geometry import shape
from shapely.geometry.polygon import orient
GPKG=HERE/'aix_recycling_access.gpkg'
COLORS=['#ffffcc','#c7e9b4','#7fcdbb','#41b6c4','#1d91c0','#225ea8','#0c2c84','#b8b8b8']
LABELS=['< 100 m','100–250 m','250–500 m','500–750 m','750–1 000 m','1 000–2 000 m','≥ 2 000 m','Non calculé']

def read(layer,bounds=None):
    with fiona.open(GPKG,layer=layer) as src:
        return [(shape(f['geometry']),dict(f['properties'])) for f in (src.filter(bbox=bounds) if bounds else src)]

def polygon_patches(g):
    for poly in (g.geoms if g.geom_type=='MultiPolygon' else [g]):
        poly=orient(poly)
        paths=[]
        for ring in [poly.exterior,*poly.interiors]:
            coords=list(ring.coords)
            paths.append(MPath(coords,[MPath.MOVETO]+[MPath.LINETO]*(len(coords)-2)+[MPath.CLOSEPOLY]))
        yield PathPatch(MPath.make_compound_path(*paths))

def map_panel(ax,b,network=False,pointsize=9):
    patches=[];colors=[]
    for g,a in read('grille_verre',b):
        ps=list(polygon_patches(g));patches.extend(ps);colors.extend([COLORS[a['class_code']]]*len(ps))
    ax.add_collection(PatchCollection(patches,facecolors=colors,edgecolors='none',zorder=1))
    roads=read('fond_voies',b)
    ax.add_collection(LineCollection([list(g.coords) for g,_ in roads],colors='#7b858c',linewidths=.35,alpha=.7,zorder=2))
    if network:
        lines=read('reseau_calcul',b)
        ax.add_collection(LineCollection([list(g.coords) for g,_ in lines],colors='#146943',linewidths=1.05,alpha=.9,zorder=3))
    for g,_ in read('commune'):
        for poly in g.geoms:ax.plot(*poly.exterior.xy,color='#283c49',lw=1.2,zorder=4)
    glass=[(g,a) for g,a in read('sites_verre',b) if a['routing_included']]
    if glass:ax.scatter([g.x for g,_ in glass],[g.y for g,_ in glass],s=pointsize,c='#173d24',edgecolors='white',linewidths=.4,zorder=5)
    for g,a in read('sites_verre',b):
        if not a['routing_included']:ax.scatter(g.x,g.y,s=90,marker='*',c='#ac408d',edgecolors='white',linewidths=.5,zorder=8)
    ax.set(xlim=(b[0],b[2]),ylim=(b[1],b[3]),aspect='equal',facecolor='#f7f6f1')
    ax.set_xticks([]);ax.set_yticks([])
    for spine in ax.spines.values():spine.set_color('#c6cece')

def scale(ax,b,length):
    x=b[0]+(b[2]-b[0])*.055;y=b[1]+(b[3]-b[1])*.055
    ax.plot([x,x+length],[y,y],color='#182d37',lw=3,zorder=15)
    ax.text(x+length/2,y+(b[3]-b[1])*.012,f'{length//1000} km' if length>=1000 else f'{length} m',ha='center',fontsize=9,zorder=15,bbox=dict(facecolor='white',alpha=.85,edgecolor='none',pad=1.5))

def main():
    inv=json.loads((HERE/'layer_inventory.json').read_text(encoding='utf-8'))
    x0,y0,x1,y1=inv['commune']['bounds'];bounds=(x0-650,y0-650,x1+650,y1+650)
    center=(896900,6272200,898900,6274200)
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10})
    fig=plt.figure(figsize=(16,10),facecolor='white')
    fig.text(.045,.952,'Aix-en-Provence · distance aller estimée vers le verre',fontsize=23,weight='bold',color='#182d37')
    fig.text(.045,.916,'Reproduction du prototype v0.1  |  Grille de 100 m  |  Résultats expérimentaux',fontsize=13,color='#52616a')
    ax=fig.add_axes([.04,.205,.51,.675]);map_panel(ax,bounds);scale(ax,bounds,3000)
    ax.set_title('Commune entière',loc='left',weight='bold',fontsize=12,pad=8)
    ax.add_patch(Rectangle((center[0],center[1]),center[2]-center[0],center[3]-center[1],fill=False,edgecolor='#c44426',lw=1.6,zorder=10))
    ax.text(.965,.965,'N ↑',transform=ax.transAxes,ha='right',fontsize=11)
    zoom=fig.add_axes([.603,.385,.352,.493]);map_panel(zoom,center,pointsize=29);scale(zoom,center,500)
    zoom.set_title('Centre d’Aix · détail du rectangle rouge',loc='left',weight='bold',fontsize=12,pad=8)
    fig.text(.603,.355,'257 emplacements de verre dans Aix\n10 323 cellules calculées sur 18 759\n8 436 cellules grises : calcul indisponible',fontsize=13,linespacing=1.65,color='#182d37',va='top')
    fig.text(.603,.224,'55 % des cellules sont calculables.\nCe chiffre ne décrit pas la part des habitants desservis.',fontsize=10.5,color='#6b4932')
    handles=[Patch(facecolor=c,label=l) for c,l in zip(COLORS,LABELS)]
    fig.legend(handles=handles,loc='lower left',bbox_to_anchor=(.04,.107),ncol=4,frameon=False,fontsize=11,columnspacing=3.1,handlelength=1.8)
    fig.legend(handles=[Line2D([],[],marker='o',color='none',markerfacecolor='#173d24',label='Site verre retenu'),Line2D([],[],marker='*',color='none',markerfacecolor='#ac408d',markersize=11,label='pav129531 : exclue du routage'),Line2D([],[],color='#7b858c',label='Rues et chemins : repères')],loc='lower left',bbox_to_anchor=(.04,.069),ncol=3,frameon=False,fontsize=10)
    fig.text(.045,.046,'Sans pondération démographique. Raccordements au réseau non validés sur le terrain. Aucun lissage des valeurs manquantes.',fontsize=10,weight='bold')
    fig.text(.045,.018,'Sources : guide du tri AMP, API Découpage administratif, © contributeurs OpenStreetMap (ODbL) · extraction : 01/10/2026\nAperçu indépendant produit depuis le GeoPackage avec Matplotlib ; ouverture et rendu dans QGIS non exécutés (QGIS absent).',fontsize=8.5,color='#52616a')
    fig.savefig(HERE/'apercu_accessibilite.png',dpi=180,facecolor='white');plt.close(fig)
    print('Main preview written',flush=True)
    samples=read('echantillon_qa')
    excluded=next((g,a) for g,a in read('sites_verre') if a['id']=='pav129531')
    fig,axes=plt.subplots(3,3,figsize=(15,15),facecolor='white')
    fig.subplots_adjust(left=.035,right=.975,bottom=.06,top=.915,hspace=.29,wspace=.1)
    fig.suptitle('Contrôle spatial · huit cellules et la borne exclue',x=.035,y=.972,ha='left',fontsize=21,weight='bold')
    fig.text(.035,.942,'Distances du prototype conservées. Fond gris : repères ; lignes vertes : réseau retenu ; trait rouge : raccordement.',fontsize=11)
    for ax,(g,a) in zip(axes.flat,[*samples,excluded]):
        radius=max(300,a['snap_m']*1.25);b=(g.x-radius,g.y-radius,g.x+radius,g.y+radius)
        map_panel(ax,b,network=True,pointsize=27)
        if 'sample_id' in a:
            connector=next(line for line,attr in read('raccordements_qa',b) if attr['sample_id']==a['sample_id'])
            title=a['sample_id']+' · '+a['grid_id']
            d='indisponible' if a['network_m'] is None else f"{a['network_m']:.1f} m"
            detail=f"Distance : {d} | raccordement : {a['snap_m']:.1f} m"
            ax.scatter(g.x,g.y,s=75,marker='+',c='#d34228',linewidths=2,zorder=9)
        else:
            connector=next(line for line,attr in read('raccordements_bornes',b) if attr['id']==a['id'])
            title='pav129531 · destination exclue'
            detail=f"Raccordement : {a['snap_m']:.1f} m > seuil 50 m"
        ax.plot(*connector.xy,color='#d34228',lw=2,zorder=8)
        ax.set_title(title+'\n'+detail,loc='left',fontsize=10,pad=7)
        scale(ax,b,200 if radius<500 else 500)
    fig.text(.035,.025,'Gris : valeur non calculée, quelle que soit la proximité visuelle des rues. Les traits de raccordement ne prouvent pas un passage praticable.\nDiagnostic géométrique uniquement — aucune validation de terrain. Sources : AMP, API Communes, © contributeurs OSM. Rendu indépendant de QGIS.',fontsize=10)
    fig.savefig(HERE/'controle_spatial.png',dpi=155,facecolor='white');plt.close(fig)
    print('QA preview written',flush=True)

if __name__=='__main__':main()
