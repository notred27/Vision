import kivy
kivy.require('2.3.0') # replace with your current kivy version !

from kivy.app import App
from kivy.uix.widget import Widget
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.gridlayout import GridLayout


from kivy.uix.camera import Camera



class MyApp(App):

    def build(self):
        parent = GridLayout(rows = 2)
        cam = Camera(play=True, index=0, resolution=(1280,4032))
        capture_btn = Button(text = 'Capture')
        parent.add_widget(cam)
        parent.add_widget(capture_btn)
        return parent


if __name__ == '__main__':
    MyApp().run()