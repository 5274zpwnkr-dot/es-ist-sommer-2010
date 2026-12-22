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


if __name__ == '__main__':
    for name in ['Gti','rs4','Porsche']:
        with open(name+'.txt','w') as f:
            for obj,v in load(name):
                print(obj.name,len(v),v.min(0).round(3),v.max(0).round(3),
                      [m.name for m in obj.data.materials if m],file=f)
            for m in bpy.data.materials:
                print(m.name, list(m.diffuse_color),[n.image.name for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image] if m.node_tree else [],file=f)
