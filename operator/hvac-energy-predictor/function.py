from math import e
import argparse
import joblib
import numpy as np
from numpy.random import rand
import pandas as pd
import os
import onnxruntime as ort


def run_prediction(input_params):
    path = 'model'
    scaler_name = 'model_mlp_cons_scaler.pkl'
    model_onnx_name = 'model_mlp_cons.onnx'

    scaler = joblib.load(os.path.join(path, scaler_name))
    session = ort.InferenceSession(os.path.join(path, model_onnx_name), providers=['CPUExecutionProvider'])

    temperature = input_params[5]
    V12 = input_params[1]
    dif_temp_V12 = abs(temperature - V12)
    V2 = input_params[2]
    dif_temp_V2 = abs(temperature - V2)
    dif_V12_V2 = abs(V12 - V2)
    input_params.pop(5)

    input_array = np.array(input_params + [dif_temp_V12, dif_temp_V2, dif_V12_V2]).reshape(1, -1)
    columns = ['V4', 'V12', 'V2', 'humidity', 'solar_radiation',
               'dif_temp_V12', 'dif_temp_V2', 'dif_V12_V2']
    input_df = pd.DataFrame(input_array, columns=columns)

    input_scaled = scaler.transform(input_df).astype(np.float32)

    input_name = session.get_inputs()[0].name
    output_name = session.get_outputs()[0].name
    prediction = session.run([output_name], {input_name: input_scaled})
    prediction_value = float(prediction[0][0])
    return prediction_value
def handler(context_object, publish, query, subscribe):
    print("===============processing function:===============")
   
    if context_object is None:
        return

    entity_id = context_object['entityId'].get('id')
    entity_type = context_object['entityId'].get('type')
    if entity_type== 'PredictionRequest':
        print("===============prediction...===============")
        attributes = context_object['attributes']
        on_hvac_count = attributes["on_hvac_count"]["value"]
        mean_hvac_setpoint = attributes["mean_hvac_setpoint"]["value"]
        mean_indoor_temp = attributes["mean_indoor_temp"]["value"]
        external_humidity = attributes["external_humidity"]["value"]
        external_temperature = attributes["external_temperature"]["value"]
        solar_radiation = attributes["solar_radiation"]["value"]
        
        prediction_value = run_prediction([on_hvac_count,  mean_hvac_setpoint, mean_indoor_temp, external_humidity, solar_radiation, external_temperature ])

        
        resultCtxObj = {}
        resultCtxObj['entityId'] = {
            'id': f"PredictionResult.HVACPredictionResult.{entity_id.split('.')[2]}",
            'type': "PredictionResult"
        }

        resultCtxObj['attributes'] = {
            'prediction_result': {'type': 'float', 'value': round(prediction_value, 3)},
            'prediction_request': {'type': 'string', 'value': entity_id}
            }
        
       


        publish(resultCtxObj)
        return
    else:
        print("===============unknown type:===============")
        print(context_object)
        return


    