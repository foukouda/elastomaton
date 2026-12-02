"""Renders the PNG views in ../images from the STEP files in ../STEP.

    pip install cascadio trimesh scipy pyvista pillow
    python rendu.py            # all views
    python rendu.py eclate     # one view: ensemble, cellule, dessus, eclate
"""
import sys
import warnings
from pathlib import Path

import numpy as np
import pyvista as pv
import trimesh
from PIL import Image

warnings.filterwarnings('ignore')
HERE = Path(__file__).resolve().parent
STEP, OUT = HERE.parent / 'STEP', HERE.parent / 'images'

ALU, ALU_DARK, CELL = '#c3c7cc', '#8c939b', '#a7b0ba'
BLUE, ORANGE, BLACK, EDGE = '#3e7d96', '#d6943a', '#2a2c30', '#1c1e22'
CARRIAGE = 5  # index of the carriage among the linear module's bodies


def parts(name):
    """Meshes of an assembly's parts, in mm, keyed by part name."""
    s = trimesh.load(str(STEP / name), force='scene')
    out = {}
    for node in s.graph.nodes_geometry:
        T, g = s.graph[node]
        m = s.geometry[g].copy()
        m.apply_transform(T)
        m.apply_scale(1000.0)  # trimesh loads STEP in metres
        out[node] = m
    return out


def poly(m):
    pd = pv.wrap(m)
    pd.point_data['Normals'] = np.asarray(m.vertex_normals)
    return pd


def machine(mc, tm):
    items = []
    rail = pv.wrap(mc['Profil']).clean()
    for i, b in enumerate(rail.split_bodies()):
        b = b.extract_surface(algorithm='dataset_surface').compute_normals(split_vertices=True, feature_angle=35)
        items.append((b, ALU_DARK if i == CARRIAGE else ALU))
    items.append((poly(mc['Cellule']), CELL))
    items.append((poly(mc['Support']), BLUE))
    items.append((poly(mc['Mors_fixe']), ORANGE))          # cell-side lower jaw
    items.append((poly(mc['Plaque_superieure']), ORANGE))  # cell-side upper plate
    return items + moving_jaw(tm, {})


def moving_jaw(tm, offsets):
    out = []
    for k, m in tm.items():
        col = BLUE if k == 'Table' else ORANGE if k.startswith('Mors') else BLACK
        group = k.rsplit('_', 1)[0] if k[-1].isdigit() else k
        out.append((poly(m).translate((0, 0, offsets.get(group, 0))), col))
    return out


def finish(rgba, path, crop, max_w=1600, pad=0.06):
    img = Image.fromarray(rgba)
    if crop:
        ys, xs = np.nonzero(rgba[..., 3] > 0)
        img = img.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
    else:
        pad = 0
    w, h = img.size
    px = int(max(w, h) * pad)
    W, H = w + 2 * px, h + 2 * px
    t = np.linspace(0, 1, H)[:, None]
    grad = (np.array([238, 241, 244]) * (1 - t) + np.array([255, 255, 255]) * t).astype(np.uint8)
    bg = Image.fromarray(np.repeat(grad[:, None, :], W, axis=1)).convert('RGBA')
    bg.alpha_composite(img, (px, px))
    out = bg.convert('RGB')
    if W > max_w:
        out = out.resize((max_w, round(H * max_w / W)), Image.LANCZOS)
    out.save(path, optimize=True)
    print('wrote', path.name, out.size)


def shoot(items, name, focal, direction, dist, size=(2400, 1600), parallel=None, crop=True):
    p = pv.Plotter(off_screen=True, window_size=list(size))
    for m, col in items:
        p.add_mesh(m, color=col, smooth_shading=True, ambient=0.22, diffuse=0.8, specular=0.25, specular_power=20)
        e = m.clean().extract_feature_edges(feature_angle=35, boundary_edges=True,
                                            non_manifold_edges=False, manifold_edges=False)
        if e.n_points:
            p.add_mesh(e, color=EDGE, line_width=1.4, opacity=0.5)
    d = np.asarray(direction, float)
    d /= np.linalg.norm(d)
    f = np.asarray(focal, float)
    p.camera_position = [tuple(f + d * dist), tuple(f), (0, 0, 1)]
    p.camera.view_angle = 25
    if parallel:
        p.enable_parallel_projection()
        p.camera.parallel_scale = parallel
    p.enable_anti_aliasing('ssaa')
    rgba = p.screenshot(None, transparent_background=True, return_img=True)
    p.close()
    finish(rgba, OUT / name, crop)


if __name__ == '__main__':
    views = sys.argv[1:] or ['ensemble', 'cellule', 'dessus', 'eclate']
    OUT.mkdir(exist_ok=True)
    tm = parts('Table_et_mors.step')
    if {'ensemble', 'cellule', 'dessus'} & set(views):
        full = machine(parts('Machine_cellule.step'), tm)
    if 'ensemble' in views:
        shoot(full, 'vue_ensemble.png', focal=(-90, 0, -8), direction=(0.55, -0.85, 0.55), dist=950)
    if 'cellule' in views:
        shoot(full, 'cote_cellule.png', focal=(-234, -5, -14), direction=(-0.7, -0.8, 0.6), dist=375,
              size=(2400, 1500), crop=False)
    if 'dessus' in views:
        shoot(full, 'vue_dessus.png', focal=(-85, 0, 0), direction=(0, -1e-4, 1), dist=1000,
              size=(2400, 1300), parallel=170)
    if 'eclate' in views:
        offsets = {'Vis_table_M5x20': 0, 'Vis_mors_M5x12': 22, 'Mors_fixe': 40, 'Mors_mobile': 70,
                   'Rondelle_M6': 85, 'Vis_serrage_M6x18': 105}
        shoot(moving_jaw(tm, offsets), 'mors_mobile_eclate.png', focal=(0, 0, 65),
              direction=(0.75, -0.9, 0.55), dist=520, size=(2000, 1900))
