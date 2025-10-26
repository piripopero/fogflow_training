# How to crate a FogFlow Operator

This document explains how to create and deploy operators in FogFlow for the HVAC energy prediction use case.

## What is a FogFlow Operator?
<div align="center">
<img src="img/operator_1.png" width=400" alt="FogFlow Operator Architecture"></div>

In FogFlow, an operator represents a type of data processing unit that:
- Receives input streams as NGSI notify messages via a listening port
- Processes the received data
- Generates results and publishes them as NGSI updates

The implementation of an operator is associated with at least one Docker image. To support various hardware architectures (e.g., X86 and ARM for 64bits or 32 bits), the same operator can be associated with multiple Docker images.
<div align="center">
<img src="img/operator_2.png" width="200" alt="FogFlow Operator Architecture">
</div>


## Operator Templates

FogFlow provides templates for three programming languages:
- **Java**
- **JavaScript** 
- **Python**

> **Note**: The official Python template from the FogFlow repository is for Python 2.7, but this repository includes an updated template for Python 3.11. The templates to use are located in the `operator/templates` directory.

### Template Structure

Each operator template includes:
- **Main file** (`main.js`, `main.py`, etc.): Contains base logic for operator interaction with FogFlow environment
- **Function file** (`function.js`, `function.py`, etc.): Contains your custom business logic
- **Dependencies file** (`requirements.txt`, `package.json`): For adding extra libraries needed by the operator

The template handles NGSI notification reception and update publishing automatically through the NGSIAgent library.

## Creating Operators from Templates

### HVAC Preprocessor Operator

#### Step 1: Define What It Should Do

**Purpose**: Process raw HVAC and weather data to create prediction requests

**What it needs to do**:
1. Count how many HVACs are currently turned ON
2. Calculate average setpoint temperature of active HVACs
3. Calculate average room temperature from active HVACs
4. Get weather data (external temperature, humidity, solar radiation)
5. Combine all this data into a single PredictionRequest

**Input**: HVACDevice entities, WeatherStation entities
**Output**: PredictionRequest entity with aggregated data

#### Step 2: Choose Programming Language

**JavaScript** - Best for simple data processing and JSON manipulation

#### Step 3: Select Template

Use `operator/template/javascript/`

#### Step 4: Modify the Function File

The following explains the changes made to the JavaScript operator template, as we chose JavaScript for this operator due to its simplicity. The result can be observed in the `operator/hvac-preprocessor` directory.

**Template Structure:**
- First, the template is prepared to modify as little as possible. The `main.js` file doesn't need to be modified as it contains the base logic for an operator and its interaction with the FogFlow environment, which is common to all FogFlow operators. It can be modified if required, but it's not recommended. Therefore, we should focus exclusively on the `function.js` file that encapsulates all the logic we need to add according to the purpose we want to achieve.

**Operator Processing:**
- Remember that an operator is seen as a processing box with input(s) and output. These inputs arrive as contextEntity, and are the EntityStreams that are designed later in the topology manager. This operator is capable of processing entities of type HVACDevice and WeatherStation, as can be seen in the function code in `function.js`:

**Key Processing Logic:**
- It's important to highlight that entities arrive after a change in the context, either creation or update, therefore, every time something changes in an HVACDevice this operator is executed
- When an HVACDevice entity arrives and the "status" attribute is ON, it means it's turned on, then it adds it to the HVAC map that the operator manages locally, recalculates the count of turned on HVACs and the averages of temperature and setpoint
- When a WeatherStation entity arrives, the environmental values necessary for the prediction request are initialized or updated
- Once the values are recalculated, the PredictionRequest is published to the nearest broker

**Important:** Generate the `node_modules` directory using the `npm install` command. For this tutorial, Node.js (v22.11.0) and npm (10.9.0) versions have been used.

Modify `function.js` with the custom logic:

```javascript
exports.handler = function(contextEntity, publish, query, subscribe)
{
	console.log("enter into the user-defined  function");

	if (contextEntity == null) {
		return;
	} 	
	if (contextEntity.attributes == null) {
		return;
	}
    const { id, type } = contextEntity.entityId;
    if (!type || !id) {
        return;
    }
    
    if (type === 'HVACDevice') {
        console.log("HVACDevice");
        const attrs = contextEntity.attributes;
        const status = attrs.status?.value;
        const indoorTemp = attrs.indoor_temp?.value;
        const setpoint = attrs.temperature_setpoint?.value;
        if (!status || !indoorTemp || !setpoint) {
            return;
        }
        if (status === 'ON') {
            if (typeof indoorTemp === 'number' && typeof setpoint === 'number') {
                activeHVACDevices.set(id, {
                    indoor_temp: indoorTemp,
                    setpoint: setpoint
                });
            } 
        } else if (status === 'OFF') {
            activeHVACDevices.delete(id);
        }

    }else if (type === 'WeatherStation') {
        console.log("WeatherStation");
        const attrs = contextEntity.attributes;

        const externalTemperature = attrs.external_temperature?.value;
        const solarRadiation = attrs.solar_radiation?.value;
        const externalHumidity = attrs.external_humidity?.value;
    
        if (typeof externalTemperature === 'number' &&
            typeof solarRadiation === 'number' &&
            typeof externalHumidity === 'number') {
            
            weatherData = {
                external_temperature: externalTemperature,
                solar_radiation: solarRadiation,
                external_humidity: externalHumidity
            };
    
        }
    }else {
        console.log("unknown type");
    }

    const hvacCount = activeHVACDevices.size;
    let totalIndoor = 0;
    let totalSetpoint = 0;

    activeHVACDevices.forEach(device => {
        totalIndoor += device.indoor_temp;
        totalSetpoint += device.setpoint;
    });

    const avgIndoor = hvacCount > 0 ? totalIndoor / hvacCount : 0;
    const avgSetpoint = hvacCount > 0 ? totalSetpoint / hvacCount : 0;

 

    const readyToPublish = hvacCount > 0 && weatherData !== null;

    if (readyToPublish) {
        console.log("=== READY TO PUBLISH ===");
        const predictionRequest = {
            entityId: {
                id: `PredictionRequest.HVACPredictionRequest.01`,
                type: 'PredictionRequest'
            },
            attributes: {
                on_hvac_count: {type: 'number', value: hvacCount},
                mean_hvac_setpoint: {type: 'number', value: avgSetpoint},
                mean_indoor_temp: {type: 'number', value: avgIndoor},
                external_humidity: {type: 'number', value: weatherData.external_humidity},
                external_temperature: {type: 'number', value: weatherData.external_temperature},
                solar_radiation: {type: 'number', value: weatherData.solar_radiation}
            }
        };
        publish(predictionRequest);
    }
}
```

The complete implementation can be found in `operator/hvac-preprocessor/function.js`

#### Step 5: Docker Commands

**Create Docker Image Locally:**

```bash
# Navigate to your operator directory
cd operator/hvac-preprocessor

# Install dependencies
npm install

# Build Docker image locally
docker build -t "<your-usernameid>/hvac-preprocessor:latest" .

# Verify the image was created
docker images | grep hvac-preprocessor
```

**Push to Docker Hub:**

```bash
# Login to Docker Hub
docker login -u <your-usernameid>

# Push to Docker Hub
docker push <your-usernameid>/hvac-preprocessor:latest
```

An example can be observed at [https://hub.docker.com/r/juansanchez7456/hvac-preprocessor](https://hub.docker.com/r/juansanchez7456/hvac-preprocessor), which is the one we will use in this tutorial.

### HVAC Energy Predictor Operator

#### Step 1: Define What It Should Do

**Purpose**: Run machine learning prediction on processed data

**What it needs to do**:
1. Validate the prediction request has all required data
2. Load the pre-trained ONNX machine learning model
3. Run inference to predict energy consumption
4. Create result with predicted kWh consumption

**Input**: PredictionRequest entity (from the preprocessor)
**Output**: PredictionResult entity with energy consumption prediction

#### Step 2: Choose Programming Language

**Python** - Best for machine learning, data science, and complex algorithms

#### Step 3: Select Template

Use `operator/template/python3/`

#### Step 4: Modify the Function File

Similar to the JavaScript operator, the template structure allows us to define the logic in a file decoupled from the rest of the common operator functionality. This file is called `function.py`.

The `handler` method is where we define the logic for our operator. In this case, since it expects a PredictionRequest entity, it checks that it contains the necessary attributes to execute the prediction. Then, through the `run_prediction` method that has been added as a custom function, it loads the prediction model in ONNX format and executes the inference. Back in the handler, the inference result is published as a PredictionResult entity.

It's important to note that the `handler` method is the main method where the logic is expressed. The necessary libraries are added in this `function.py` file, but you need to keep in mind that they also need to be added to `requirements.txt` for packaging the Docker image.

Modify `function.py` with the custom logic:

```python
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
```

The complete implementation can be found in `operator/hvac-energy-predictor/function.py`

#### Step 5: Docker Commands

**Create Docker Image Locally:**

```bash
# Navigate to your operator directory
cd operator/hvac-energy-predictor

# Install dependencies
pip install -r requirements.txt

# Build Docker image locally
docker build -t "<your-usernameid>/hvac-energy-predictor:latest" .

# Verify the image was created
docker images | grep hvac-energy-predictor
```

**Push to Docker Hub:**

```bash
# Login to Docker Hub
docker login -u <your-usernameid>

# Push to Docker Hub
docker push <your-usernameid>/hvac-energy-predictor:latest
```

An example can be observed at [https://hub.docker.com/r/juansanchez7456/hvac-energy-predictor](https://hub.docker.com/r/juansanchez7456/hvac-energy-predictor), which is the one we will use in this tutorial.


