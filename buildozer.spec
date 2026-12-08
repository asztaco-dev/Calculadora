
[app]

title = Calculadora
package.name = calculadora
package.domain = org.test

source.dir = .
source.include_exts = py,png,jpg,kv,atlas

version = 0.1

requirements = python3==3.10.11,hostpython3==3.10.11,kivy==2.3.1,pillow

presplash.filename = %(source.dir)s/calcu.png
icon.filename = %(source.dir)s/calcu.png

orientation = portrait
fullscreen = 0

android.api = 35
android.minapi = 23
android.ndk = 27c
android.build_tools_version = 35.0.0

android.archs = arm64-v8a, armeabi-v7a

android.accept_sdk_license = True
android.allow_backup = True

android.debug_artifact = apk

p4a.bootstrap = sdl2
p4a.fork = kivy
p4a.branch = master

[buildozer]

log_level = 2
warn_on_root = 1
