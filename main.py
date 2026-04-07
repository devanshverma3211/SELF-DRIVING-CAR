import socketio
import eventlet
import numpy as np
from flask import Flask
from tensorflow.keras.models import load_model
from tensorflow.keras.losses import mse

import base64
from io import BytesIO
from PIL import Image
import cv2
 
sio = socketio.Server()
 
app = Flask(__name__) 
speed_limit = 10
def img_preprocess(img):
    img = img[60:155,:,:]
    img = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)
    img = cv2.GaussianBlur(img,  (3, 3), 0)
    img = cv2.resize(img, (200, 66))
    img = img/255
    return img
 
 
@sio.on('telemetry')
def telemetry(sid, data):
    speed = float(data['speed'])
    image = Image.open(BytesIO(base64.b64decode(data['image'])))
    image = np.asarray(image)
    image = img_preprocess(image)
    image = np.array([image])
    steering_angle = float(model.predict(image))-0.05
    throttle = 0.7 - speed/speed_limit
    print('Steering Angle{} Throttle{} Speed{}'.format(steering_angle, throttle, speed))
    send_control(steering_angle, throttle)
 
 
 
@sio.on('connect')
def connect(sid, environ):
    print('Connected')
    send_control(0, 0)
 
def send_control(steering_angle, throttle):
    sio.emit('steer', data = {
        'steering_angle': steering_angle.__str__(),
        'throttle': throttle.__str__()
    })
custom_object = {"mse":mse}
 
if __name__ == '__main__':
    model = load_model('60_epochs_nividia_gR.h5' , custom_objects = custom_object)
    app = socketio.Middleware(sio, app)
    eventlet.wsgi.server(eventlet.listen(('', 4567)), app)
    