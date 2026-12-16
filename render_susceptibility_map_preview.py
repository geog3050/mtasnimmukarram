import json
import numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, BoundaryNorm
from matplotlib.patches import Patch, Polygon as MplPolygon, Rectangle
import rasterio
from rasterio.enums import Resampling

SRC='/home/hatch/workspace/caglar_sees/OUTPUT/flood_susceptibility_lightgbm.tif'
OUT='/home/hatch/workspace/caglar_github_repo/susceptibility_map_preview_v2.png'
breaks=[0,0.068,0.220,0.450,0.736,1.0]
colors=['#006837','#8DC63F','#ffff19','#ff991d','#ff1b1a']
labels=['Very low (0.000–0.068)','Low (0.068–0.220)','Moderate (0.220–0.450)','High (0.450–0.736)','Very high (0.736–1.000)']
shares=[79,10,4,3,4]
with rasterio.open(SRC) as s:
    a=s.read(1,out_shape=(s.height//3,s.width//3),resampling=Resampling.nearest)
    b=s.bounds
a=np.where(a==-9999,np.nan,a)
cls=np.digitize(a,breaks[1:-1])
cls=np.where(np.isnan(a),np.nan,cls)

fig,ax=plt.subplots(figsize=(9,11))
fig.subplots_adjust(left=0.03,right=0.97,top=0.93,bottom=0.10)
ax.imshow(cls,extent=[b.left,b.right,b.bottom,b.top],origin='upper',
          cmap=ListedColormap(colors),vmin=0,vmax=4,interpolation='nearest',aspect='equal')
for path,lw in [('/home/hatch/workspace/caglar_sees/INPUT/subwatersheds_huc8.geojson',0.9),
                ('/home/hatch/workspace/caglar_sees/INPUT/basin_boundary.geojson',1.6)]:
    gj=json.load(open(path))
    for f in gj['features']:
        g=f['geometry']; polys=g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]
        for poly in polys:
            for ring in poly:
                xy=np.array(ring); ax.plot(xy[:,0],xy[:,1],color='#000000',lw=lw)
ax.set_xlim(b.left-6000,b.right+6000); ax.set_ylim(b.bottom-6000,b.top+6000)
ax.axis('off')
ax.set_title('Cedar River Basin Flood Susceptibility — LightGBM',fontsize=17,color='#000000',pad=14)

# Professional hollow north arrow, top-left empty space, N below
nx,ny=0.075,0.885
fig.add_artist(MplPolygon([(nx-0.016,ny),(nx+0.016,ny),(nx,ny+0.052)],closed=True,
    facecolor='none',edgecolor='#000000',linewidth=1.8,transform=fig.transFigure,clip_on=False,zorder=6))
fig.text(nx,ny-0.006,'N',ha='center',va='top',fontsize=15,fontweight='bold',color='#000000')

# Bigger donut, top-right empty corner
donut=fig.add_axes([0.655,0.705,0.315,0.235])
wedges,_=donut.pie(shares,colors=colors,startangle=90,counterclock=False,
    wedgeprops=dict(width=0.44,edgecolor='#000000',linewidth=1.0))
donut.text(0,0,'LightGBM',ha='center',va='center',fontsize=13,color='#000000')
for w,sh in zip(wedges,shares):
    ang=np.deg2rad((w.theta1+w.theta2)/2)
    r=0.78
    idx0=list(wedges).index(w)
    if idx0 in (3,4): r=1.14
    x,y=r*np.cos(ang),r*np.sin(ang)
    tc='white' if sh in (79,3,4) and colors[shares.index(sh)]!='#ffff19' else 'black'
    # explicit: white on dark green/orange/red, black on light green/yellow
    idx=list(wedges).index(w)
    tc='white' if idx==0 else 'black'
    donut.text(x,y,f'{sh}%',ha='center',va='center',fontsize=12.5,color=tc)
donut.set(aspect='equal')

# Scale bar bottom-left: 0-25-50 km
sx,sy=b.left+2000,b.bottom+12000
for i in range(2):
    ax.add_patch(Rectangle((sx+i*25000,sy),25000,1800,facecolor='#000000' if i else 'white',edgecolor='#000000',lw=1.2))
for x,t in [(sx,'0'),(sx+25000,'25'),(sx+50000,'50 km')]:
    ax.text(x,sy+4500,t,ha='center',va='bottom',fontsize=10)

handles=[Patch(facecolor=c,edgecolor='#000000',label=l) for c,l in zip(colors,labels)]
ax.legend(handles=handles,loc='upper center',bbox_to_anchor=(0.5,-0.015),ncol=3,frameon=False,fontsize=10.5)
fig.savefig(OUT,dpi=600)
print(OUT)
