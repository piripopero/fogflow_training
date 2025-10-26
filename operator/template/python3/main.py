from flask import Flask, jsonify, abort, request, make_response
import requests
import json
import time
import datetime
import threading
import os
import function as func

app = Flask(__name__, static_url_path="")

# global variables
brokerURL = ''
outputs = []
timer = None
lock = threading.Lock()
counter = 0

# ERROR HANDLERS
@app.errorhandler(400)
def bad_request(error):
    return make_response(jsonify({'error': 'Bad request'}), 400)

@app.errorhandler(404)
def not_found(error):
    return make_response(jsonify({'error': 'Not found'}), 404)

# ADMIN ENDPOINT
@app.route('/admin', methods=['POST'])
def admin():
    if not request.is_json:
        abort(400)

    configObjs = request.get_json()
    handleConfig(configObjs)
    print(configObjs)

    return jsonify({'responseCode': 200})

# NOTIFY ENDPOINT
@app.route('/notifyContext', methods=['POST'])
def notifyContext():
    print("=============notify=============")

    if not request.is_json:
        abort(400)

    objs = readContextElements(request.get_json())

    global counter
    counter = counter + 1

    print(objs)

    handleNotify(objs)

    return jsonify({'responseCode': 200})


def element2Object(element):
    ctxObj = {}

    ctxObj['entityId'] = element.get('entityId', {})

    ctxObj['attributes'] = {}
    for attr in element.get('attributes', []):
        ctxObj['attributes'][attr['name']] = {'type': attr['type'], 'value': attr['value']}

    ctxObj['metadata'] = {}
    for meta in element.get('domainMetadata', []):
        ctxObj['metadata'][meta['name']] = {'type': meta['type'], 'value': meta['value']}

    return ctxObj

def object2Element(ctxObj):
    ctxElement = {}

    ctxElement['entityId'] = ctxObj.get('entityId', {})

    ctxElement['attributes'] = []
    for key, attr in ctxObj.get('attributes', {}).items():
        ctxElement['attributes'].append({'name': key, 'type': attr['type'], 'value': attr['value']})

    ctxElement['domainMetadata'] = []
    for key, meta in ctxObj.get('metadata', {}).items():
        ctxElement['domainMetadata'].append({'name': key, 'type': meta['type'], 'value': meta['value']})

    return ctxElement


def readContextElements(data):
    print(data)
    ctxObjects = []

    for response in data.get('contextResponses', []):
        if response.get('statusCode', {}).get('code') == 200:
            ctxObj = element2Object(response.get('contextElement', {}))
            ctxObjects.append(ctxObj)

    return ctxObjects

def handleNotify(contextObjs):
    for ctxObj in contextObjs:
        processInputStreamData(ctxObj)

def processInputStreamData(obj):
    print('===============receive context entity====================')
    print(obj)
    try:
        func.handler(obj, publishResult, None, None)
    except Exception as error:
        print(f"Error processing object: {error}")


def handleConfig(configurations):
    global brokerURL
    global outputs
    for config in configurations:
        if config.get('command') == 'CONNECT_BROKER':
            brokerURL = config.get('brokerURL', '')
        if config.get('command') == 'SET_OUTPUTS':
            outputs.append({'id': config.get('id'), 'type': config.get('type')})
    
# def handleTimer():
#     global timer

#     entity = {}
#     entity['id'] = "result.01"
#     entity['type'] = "Result"
#     entity['counter'] = counter

#     publishResult(entity)

#     timer = threading.Timer(10, handleTimer)
#     timer.start()


def publishResult(result):
    print("===============publishing result:===============")
    print(result)
    try:
        updateContext(result)
    except Exception as error:
        print(f"Error updating context: {error}")

def updateContext(ctxObj):
    global brokerURL
    print("===============brokerURL:===============")
    print(brokerURL)
    if brokerURL == '':
        return
    
    print("===============updating context:===============")

    ctxElement = object2Element(ctxObj)

    updateCtxReq = {
        'updateAction': 'UPDATE',
        'contextElements': [ctxElement]
    }

    headers = {'Accept': 'application/json', 'Content-Type': 'application/json'}
    try:
        response = requests.post(brokerURL + '/updateContext', data=json.dumps(updateCtxReq), headers=headers)
        if response.status_code != 200:
            print('failed to update context')
            print(response.text)
    except Exception as e:
        print(f"Error connecting to broker: {e}")

                             
if __name__ == '__main__':
    # handleTimer()

    myport = int(os.environ.get('myport', 5000))

    myCfg = os.environ.get('adminCfg', '[]')
    adminCfg = json.loads(myCfg)
    handleConfig(adminCfg)

    app.run(host='0.0.0.0', port=myport)

    if timer:
        timer.cancel()
    
