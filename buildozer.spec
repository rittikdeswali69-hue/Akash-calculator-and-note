[app]

title = My Kivy App

package.name = mykivyapp
package.domain = org.example

source.dir = .
source.include_exts = py,kv,png,jpg,jpeg,atlas,txt,json

version = 1.0

requirements = python3==3.11.5,hostpython3==3.11.5,kivy

orientation = portrait

fullscreen = 0

[buildozer]

log_level = 2
warn_on_root = 0

[app]

android.api = 33
android.minapi = 21
android.ndk = 25b
android.build_tools = 33.0.2

android.archs = arm64-v8a,armeabi-v7a

android.accept_sdk_license = True

android.permissions = INTERNET

android.private_storage = True

p4a.branch = v2024.01.21

p4a.bootstrap = sdl2
