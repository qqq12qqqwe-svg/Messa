
[app]

title = Messa

package.name = messa

package.domain = com.messa

source.dir = .

source.include_exts = py,png,jpg,kv,atlas,ttf,txt,json

source.exclude_dirs = .git,.github,.buildozer,venv

version = 1.0

requirements = python3,kivy,requests

orientation = portrait

fullscreen = 0

android.permissions = INTERNET

android.api = 35

android.minapi = 23

android.ndk = 25b

android.build_tools_version = 35.0.0

android.archs = arm64-v8a, armeabi-v7a

android.accept_sdk_license = True

[buildozer]

log_level = 2

warn_on_root = 1
