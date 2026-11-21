"""Reproducible CAD export and real-geometry preview pipeline."""
import json
from pathlib import Path
import hashlib
import numpy as np
import cadquery as cq
import trimesh
from PIL import Image,ImageDraw,ImageFont
from .specs import ProfileSpec
from .mounts import MountSpec,mounting_assembly,mount_manifest

COLORS={
 'rail':(171,187,199),
 'bracket':(57,137,180),
 'tnut':(93,112,129),
 'screw':(211,151,63),
 'key':(89,150,117),
}

def _color_for(name):
    for key,color in COLORS.items():
        if name.startswith(key): return color
    return (145,156,167)

def triangulate(shape, tolerance=0.48):
    """Tessellate a completed BREP; preview/export never generates synthetic geometry."""
    vectors,indices=shape.tessellate(tolerance)
    verts=np.asarray([v.toTuple() for v in vectors],dtype=float)
    faces=np.asarray(indices,dtype=np.int64)
    return trimesh.Trimesh(vertices=verts,faces=faces,process=False)

def _font(size):
    try: return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',size)
    except OSError: return ImageFont.load_default()

def render_iso(parts, path, title, subtitle='', size=(1400,1050)):
    """True orthographic mesh projection shaded from tessellated BREP facets."""
    eye=np.array([1.8,2.4,1.35],dtype=float);eye/=np.linalg.norm(eye)
    right=np.cross(np.array([0.,0.,1.]),eye);right/=np.linalg.norm(right)
    up=np.cross(eye,right);up/=np.linalg.norm(up)
    projected=[]; all_points=[]
    light=np.array([.3,.7,.8]);light/=np.linalg.norm(light)
    for name,shape in parts.items():
        mesh=triangulate(shape)
        verts=mesh.vertices
        coords=np.stack((verts@right,verts@up,verts@eye),axis=1)
        all_points.append(coords[:,:2])
        if len(mesh.faces)>0:
            triangles=coords[mesh.faces]
            normals=np.cross(verts[mesh.faces[:,1]]-verts[mesh.faces[:,0]],
                             verts[mesh.faces[:,2]]-verts[mesh.faces[:,0]])
            lens=np.linalg.norm(normals,axis=1)
            normals/=np.maximum(lens[:,None],1e-10)
            shade=(.50+.40*np.abs(normals@light))
            for i in range(len(triangles)):
                projected.append((float(np.mean(triangles[i,:,2])),triangles[i,:,:2],
                                  tuple(int(min(255,max(0,c*shade[i]))) for c in _color_for(name))))
    pts=np.concatenate(all_points)
    lo=np.min(pts,axis=0);hi=np.max(pts,axis=0)
    extent=np.maximum(hi-lo,1)
    w,h=size
    scale=min((w-220)/extent[0],(h-260)/extent[1])
    center=(hi+lo)/2
    img=Image.new('RGB',(w,h),(245,248,251))
    d=ImageDraw.Draw(img)
    d.rounded_rectangle((20,20,w-20,h-20),20,fill=(254,254,255),outline=(224,231,239),width=3)
    d.text((65,48),title,font=_font(34),fill=(23,43,61))
    d.text((65,96),subtitle,font=_font(20),fill=(90,109,125))
    def pixel(tri):
        x=w/2+(tri[:,0]-center[0])*scale
        y=h/2-(tri[:,1]-center[1])*scale+35
        return list(map(tuple,np.stack((x,y),axis=1)))
    for dep,triangle,color in sorted(projected,key=lambda rec:rec[0]):
        d.polygon(pixel(triangle),fill=color)
    d.text((65,h-82),'Actual CadQuery BREP tessellation  |  not a photograph  |  fit unverified',
           font=_font(18),fill=(101,116,130))
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True);img.save(path)
    return path

def render_cross_section(profile, path, length_mm=12, size=(1100,1000)):
    """Cap triangulation projected in orthographic XY (holes remain transparent)."""
    from .profiles import extrusion
    solid=extrusion(profile,length_mm)
    verts,faces=solid.tessellate(.12)
    coords=np.asarray([v.toTuple() for v in verts]);tris=np.asarray(faces)
    w,h=size
    img=Image.new('RGB',(w,h),(246,249,252));d=ImageDraw.Draw(img)
    d.rounded_rectangle((24,24,w-24,h-24),18,fill=(255,255,255),outline=(219,227,236),width=3)
    d.text((65,50),f'{profile.profile_id} | end section',font=_font(33),fill=(24,47,65))
    d.text((65,99),f'{profile.width_mm:g} x {profile.height_mm:g} mm  |  slots: {len(profile.slots)}',font=_font(22),fill=(85,105,122))
    scale=min((w-260)/profile.width_mm,(h-280)/profile.height_mm)
    def pp(x,y): return (w/2+x*scale,h/2-y*scale+33)
    # Only the Z+ end-cap triangles; other faces are not the cut cross-section.
    for triangle in tris:
        t=coords[triangle]
        if np.all(np.abs(t[:,2]-length_mm/2)<1e-5):
            d.polygon([pp(x,y) for x,y,_ in t],fill=(185,200,211))
    d.text((65,h-76),'End cap from actual CAD  |  nominal slot profile: PHOTO-DERIVED / UNVERIFIED',
           font=_font(18),fill=(94,112,129))
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True);img.save(path)
    return path

def export_parts(parts, profile, mount, root, length_mm=120, *, viewer=True):
    """Write STEP and STL for reusable individual parts, assembly manifest and previews."""
    from .mounts import mounting_bracket,locating_key
    from .profiles import extrusion,cross_section_area_mm2
    root=Path(root);(root/'step').mkdir(parents=True,exist_ok=True)
    (root/'stl').mkdir(parents=True,exist_ok=True)
    (root/'previews').mkdir(parents=True,exist_ok=True)
    (root/'docs').mkdir(parents=True,exist_ok=True)
    (root/'viewer').mkdir(parents=True,exist_ok=True)
    solids={'rail':extrusion(profile,length_mm),'bracket':mounting_bracket(profile,mount),
            'standalone_key':locating_key(profile,mount)}
    records={}
    for key,shape in solids.items():
        filename=f'{profile.profile_id}_{key}'
        step=root/'step'/f'{filename}.step'
        stl=root/'stl'/f'{filename}.stl'
        cq.exporters.export(shape,str(step),exportType='STEP')
        cq.exporters.export(shape,str(stl),exportType='STL',tolerance=.10,angularTolerance=.12)
        records[key]={'step':str(step.relative_to(root)), 'stl':str(stl.relative_to(root)),
                      'volume_mm3':round(shape.Volume(),4),
                      'sha256_step':hashlib.sha256(step.read_bytes()).hexdigest()}
    render_cross_section(profile,root/'previews'/f'{profile.profile_id}_section.png')
    render_iso(parts,root/'previews'/f'{profile.profile_id}_mount_assembly.png',
               f'{profile.profile_id} | indexed mounting interface',
               f'{length_mm:g} mm rail  -  {len(mount.hole_centers(profile))} x nominal M5  -  {mount.face} face')
    render_iso({'standalone_key':solids['standalone_key']},
               root/'previews'/f'{profile.profile_id}_standalone_key.png',
               f'{profile.profile_id} | standalone sliding key',
               'Optional part: NEVER combine with integrated mounting tongues')
    manifest={'version':'0.1.0','profile':profile.to_dict(), 'length_mm':length_mm,
              'area_mm2':round(cross_section_area_mm2(profile),6),
              'mount':mount_manifest(profile,mount),'exports':records,
              'fit_status':'UNVERIFIED',
              'disclaimer':'Photo-derived nominal T-slot; physical measurements required before installation.'}
    (root/'docs'/f'{profile.profile_id}_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
    if viewer:
        export_viewer(parts,root/'viewer'/f'{profile.profile_id}.html',
                      title=f'{profile.profile_id} | CAD assembly')
    return manifest

def export_viewer(parts,path,title):
    """Fully self-contained offline 3D viewer, no internet/CDN required."""
    try:
        from plotly import graph_objects as go
        from plotly.offline import plot
    except ImportError as exc:
        raise RuntimeError('Install with pip install -e ".[viewer]" for offline 3D viewer') from exc
    fig=go.Figure()
    for name,shape in parts.items():
        mesh=triangulate(shape,0.42)
        v=mesh.vertices;f=mesh.faces
        col=_color_for(name)
        fig.add_trace(go.Mesh3d(x=v[:,0],y=v[:,1],z=v[:,2],
          i=f[:,0],j=f[:,1],k=f[:,2],
          name=name,hovertemplate=f'{name}<extra></extra>',
          color=f'rgb({col[0]},{col[1]},{col[2]})',
          flatshading=True,opacity=0.97,showlegend=True,
          lighting={'ambient':.75,'diffuse':.75,'specular':.2}))
    fig.update_layout(title={'text':title,'font':{'size':19}},
      scene={'aspectmode':'data','xaxis_title':'X mm','yaxis_title':'Y mm','zaxis_title':'Z mm'},
      margin={'l':0,'r':0,'t':60,'b':0},
      legend={'orientation':'h','y':-.08},paper_bgcolor='white')
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    plot(fig,filename=str(path),auto_open=False,include_plotlyjs=True)
    return path
