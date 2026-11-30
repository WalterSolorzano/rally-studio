# packaging/ — capas de instalación

`capas.json` describe qué entra en el instalador base (**core**) y qué se instala bajo
demanda (**extensiones**: blender, voz_vox, chatterbox, traduccion). `brain/corpus` se
descarga aparte (`descarga_diferida`): el paquete base no lleva datos de proyecto.

PyInstaller y los instaladores `.exe`/`.pkg`/`.AppImage` van en un plan propio que consume
este manifiesto.
