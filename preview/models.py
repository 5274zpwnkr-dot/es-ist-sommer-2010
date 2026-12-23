import bpy
import numpy as np


def load(name):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if bpy.ops.import_scene.gltf(filepath=name+'.glb') != {'FINISHED'}:
        raise ValueError(name)
    meshes = []
    for obj in bpy.context.scene.objects:
        if obj.type != 'MESH' or not obj.data.polygons or obj.hide_render:
            continue
        coords = np.empty(len(obj.data.vertices)*3, np.float32)
        obj.data.vertices.foreach_get('co', coords)
        m = np.array(obj.matrix_world)
        meshes.append((obj, coords.reshape(-1,3) @ m[:3,:3].T + m[:3,3]))
    vertices = np.concatenate([v for _,v in meshes])
    lo, hi = np.percentile(vertices, [1,99], axis=0)
    margin = (hi-lo)*.25
    body = vertices[((vertices>=lo-margin)&(vertices<=hi+margin)).all(1)]
    lower, upper = body.min(0), body.max(0)
    scale = {'Gti':4.27,'rs4':4.72,'Porsche':4.51}[name]/max(upper-lower)
    origin = (lower+upper)/2
    origin[2] = lower[2]
    return [(obj,(v-origin)*scale) for obj,v in meshes]


def export(model='Gti', prefix=''):
    from PIL import Image
    textures = {}
    chunks = []
    for obj,v in load(model):
        mesh = obj.data
        mat = obj.active_material
        if not mat or np.abs(v).max()>5:
            continue
        name = mat.name
        if name in ('Light_Gl','Light_glass_2','interior','Interior_tiled','engine','Internal','glass_light','emiss1'):
            continue
        kind = 1
        color = np.power(mat.diffuse_color[:3],.45)
        if name in ('CaarPaaint','car_paint','CarPaint'):
            kind = 2
        if name in ('windows','D_glass','glass'):
            kind = 3
        if name.startswith('red_glass'):
            kind = 4
        if name in ('Silver_Rim','Chrome_Rim','mirror','Niquel','Chrome_S','rim_Color','mirrors'):
            kind = 5
        if name in ('Light','glow','Light_R'):
            kind = 6
        if name in ('trim_plastic','glass_surr','CarPaint_2'):
            color = [.07,.08,.095]
        if name=='plate':
            kind = 7
            color = [.07,.08,.09]
        hub = np.zeros(3)
        if 'wheel' in name.lower() or name.endswith('_Rim') or name=='rimB':
            hub = [0,-1.268 if v[0,1]<0 else 1.375,.32]
        if model=='rs4' and (name=='tyre' or obj.name in ('Object_50','Object_80','Object_86','Object_95')):
            hub = [0,-1.4725 if v[0,1]<0 else 1.3405,.335]
        mesh.calc_loop_triangles()
        ids = np.empty(3*len(mesh.loop_triangles),np.int32)
        mesh.loop_triangles.foreach_get('loops',ids)
        index = np.empty(len(mesh.loops),np.int32)
        mesh.loops.foreach_get('vertex_index',index)
        normals = np.empty(3*len(index),np.float32)
        mesh.corner_normals.foreach_get('vector',normals)
        normals = normals.reshape(-1,3) @ np.linalg.inv(np.array(obj.matrix_world)[:3,:3])
        normals /= np.maximum(1e-8,np.linalg.norm(normals,axis=1,keepdims=True))
        uv = np.zeros((len(index),3),np.float32)
        uv[:,2] = -1
        if mat.node_tree and mesh.uv_layers and kind in (1,6):
            shader = next((n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
            if shader:
                nodes = [l.from_node for l in shader.inputs['Base Color'].links]
                while nodes:
                    node = nodes.pop(0)
                    if node.type=='TEX_IMAGE':
                        img = node.image
                        if img.name not in textures:
                            data = np.empty(img.size[0]*img.size[1]*4,np.float32)
                            img.pixels.foreach_get(data)
                            pixels = data.reshape(img.size[1],img.size[0],4)
                            if img.colorspace_settings.name=='sRGB':
                                # Blender's pixel API supplies scene-linear RGB.
                                pixels[:,:,:3] = np.maximum(0,pixels[:,:,:3])**.455
                            image = Image.fromarray((pixels.clip(0,1)*255).astype('u1'))
                            textures[img.name] = np.asarray(image.resize((1024,1024)))
                        uv[:,2] = list(textures).index(img.name)
                        coords = np.empty(2*len(index),np.float32)
                        mesh.uv_layers.active.data.foreach_get('uv',coords)
                        uv[:,:2] = coords.reshape(-1,2)
                        break
                    nodes.extend(l.from_node for i in node.inputs for l in i.links)
        constants = np.tile([*color,kind,*hub],(len(index),1))
        if model=='Porsche' and name in ('rim_Color','Rims','tire','disk'):
            constants[:,5] = np.where(v[index,1]<0,-1.231,1.209)
            constants[:,6] = .345
        if model=="rs4" and name=="glass":
            tris = ids.reshape(-1,3)
            ids = tris[v[index[tris],2].mean(1)>.86].ravel()
        chunks.append(np.column_stack((v[index],normals,constants,uv))[ids])
    car = np.concatenate(chunks).astype('f4')
    assert np.isfinite(car).all() and (car[:,9]==2).any() and (car[:,12]>0).any()
    np.save(prefix+'car.npy',car)
    np.save(prefix+'textures.npy',np.stack(list(textures.values())))


if __name__ == '__main__':
    import sys
    export()
    if '--full' in sys.argv:
        export('rs4','audi')
        export('Porsche','turbo')
