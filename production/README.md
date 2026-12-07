# Production inputs

The browser build reads the finished PNG textures and MP3 mix in the repository root. The scripts in this folder show how the procedural maps and soundtrack were produced.

## Sound

`mix.py` builds a 27-second, 48 kHz stereo master. It takes paddle and splash timing from `beats.json`, places the thunder after each flash, and filters the mix during submersion. The original recording URLs, local names and SHA-256 digests are in [recordings.txt](recordings.txt). See [credits.txt](../credits.txt) for authors and licenses.

To rebuild the mix, place the recordings listed in the manifest in this folder under their listed filenames. From this folder, run:

```sh
python -m pip install numpy scipy soundfile
python mix.py
ffmpeg -i storm.wav -c:a libmp3lame -b:a 320k storm.mp3
```

## Textures

`texture.py` generates the tiled field used for surface detail. `bolts.py` generates four seeded branching lightning shapes. Run the following from this folder to recreate the PNGs here:

```sh
python -m pip install numpy Pillow opencv-python
python texture.py
python bolts.py
```

The cloud and mountain panorama is the original ImageGen asset. Its [prompt](../bg-prompt.txt) accompanies the image.
