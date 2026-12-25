# Mini Reggie on his talking base, version 1

Dr. O's design. DO NOT PRINT YET: see the build book.

- `newq.npz`, `newcol.npz`: light copy of Dr. O's model `Reggie_robot_v1.glb` (shape, and which color goes where).
- `skin.py`: straightens him, scales him to 203 mm, makes clean color edges. Run first; writes `skin.npz`.
- `path.py`: the wire way down the back leg (`wire.npy`).
- `dog.py`: neck cut, servo pocket, hub, stop, paw screws. `base.py`: box, door, lock, lid, bowl, reader holder, food box, dinner.
- `prints.py FOLDER`: writes the painted print files. `export.py FOLDER` and `tabs.py FOLDER`: write the 3D design page's files.
- `t3.py`, `d3.py`, then `checks.py`, `thick.py`, `paw.py`, `eye.py`, `tst.py`, `remesh.py`: the checks. `final.py`: the pictures.
