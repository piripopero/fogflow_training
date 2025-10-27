#  Training: Deploy HVAC Energy Prediction Model with FogFlow 

This repository contains a FogFlow tutorial that demonstrates how to build a real-time energy prediction system for HVAC devices using the FogFlow framework.

## Overview

This tutorial provides a hands-on example of FogFlow's capabilities through a practical use case: predicting energy consumption of HVAC (Heating, Ventilation, and Air Conditioning) devices in smart buildings. The system processes real-time data from HVAC devices and weather stations to generate energy consumption predictions for the next hour using machine learning models.

![FogFlow Training Service Diagram](img/fogflow_training_service_diagram.png)


## Getting Started

This tutorial assumes basic knowledge of Docker, Node.js, and Python. The examples are designed to be educational and can be adapted for different use cases.

For detailed implementation steps and FogFlow concepts, refer to the operator documentation and configuration files in this repository.

## 1.  Deployment

This project uses Docker and Docker Compose for deployment. The following sections detail how to deploy a FogFlow node and the configuration files to consider.

In the `deployment` directory, you can find two subdirectories: `cloud` and `edge`, which allow you to deploy FogFlow nodes for cloud or edge scenarios.

### Cloud Deployment

The cloud FogFlow node includes the following services:
- **Designer**: Web interface for managing FogFlow system
- **Discovery**: Service discovery component
- **Topology Master**: Manages service topology and orchestration
- **Cloud Broker**: NGSI broker for cloud context management
- **Cloud Worker**: Executes operators in cloud environment
- **RabbitMQ**: Message broker for inter-service communication, also for orchestrating cloud and edge workers.
- **Nginx**: Reverse proxy for web services

The configuration for the cloud deployment is included in the `config.json` file. You need to edit this file according to your configuration:

```json
{
    "my_hostip": "<external-ip>",
    "physical_location":{
        "longitude": -1.1740530361225003,
        "latitude": 38.023746376923064
    },
    "site_id": "001",
    "logging":{
        "info":"stdout",
        "error":"stdout",
        "protocol": "stdout",
        "debug": "stdout"
    },
    "discovery": {
        "http_port": 8090,
        "storeOnDisk": false,
        "delayStoreOnFile" : 3
    },
    "broker": {
        "http_port": 8070,
        "heartbeat_interval": 30
    },     
    "master": {
        "ngsi_agent_port": 1060,
        "rest_api_port": 8010,
        "infinite_reconnection_tries": true    
    },
    "worker": {
        "container_autoremove": false,
        "start_actual_task": true,
        "capacity": 8,
        "heartbeat_interval": 30,
        "detection_duration": 10,
        "infinite_reconnection_tries": true
    },
    "designer": {
        "webSrvPort": 8080,
        "agentPort": 1030,
        "ldAgentPort":1090,
        "doNotInitApplications":false
    },    
    "rabbitmq": {
        "port": 5672,
        "username": "admin",
        "password":"mypass"
    },
    "https": {
        "enabled" : false
    },
    "persistent_storage": {
        "port": 9082
    }     
}
```

Key configuration parameters:

- **my_hostip**: The IP of the FogFlow cloud node and this IP address should be accessible to the FogFlow edge node. Please DO NOT use "127.0.0.1" for this. 
- **site_id**: Each FogFlow node (either cloud node or edge node) requires to have a unique string-based ID to identify itself in the system.
- **physical_location**: The geo-location of the FogFlow node.
- **worker.capacity**: It means the maximal number of docker containers that the FogFlow node can invoke.

**Important**

Please DO NOT use "127.0.0.1" as the IP address of my_hostip, because they will be used by a running task inside a docker container. You should use an  IP address accessible from edge workers and external consumers or providers.


To launch the cloud deployment, navigate to the `deployment/cloud` directory and run:

```bash
docker compose up -d
```

To check if all services are running properly, use:

```bash
docker compose ps 
```

To stop the cloud deployment:

```bash
docker compose down
```

### Edge Deployment

The edge deployment implements only a **Worker** and **Broker**, which extends FogFlow's computing capabilities to edge scenarios. This lightweight deployment is designed for edge computing environments where resources are limited but processing power is needed close to data sources. You can also deploy a edge node containg only a worker.

The edge node can process data in the edge broker and communicate with the cloud infrastructure when needed, making it ideal for scenarios requiring low latency and reduced bandwidth usage.

**Note**: Edge deployment is optional for this tutorial, but it's important to understand how to deploy it for real-world scenarios where edge computing capabilities are required.

The edge configuration is included in the `config.json` file:

```json
{
    "coreservice_ip": "<cloud_fogflow_ip>",   
    "my_hostip": "<external_ip",  
    "physical_location":{
        "longitude": -1.1722807824075399,
        "latitude": 38.024119233294556
    },
    "site_id": "002",
    "logging":{
        "info":"stdout",
        "error":"stdout",
        "protocol": "stdout",
        "debug": "stdout"
    },
    "discovery": {
        "http_port": 8090           
    },
    "broker": {
        "http_port": 8060,
        "heartbeat_interval": 30
    },     
    "worker": {
        "container_autoremove": false,
        "start_actual_task": true,
        "capacity": 4,
        "heartbeat_interval": 30,
        "detection_duration": 10
    },
    "rabbitmq": {
        "port": 5672,
        "username": "admin",
        "password":"mypass"
    },
    "https": {
        "enabled" : false
    }
}
```

Key edge configuration parameters:

- **coreservice_ip**: Please refer to the configuration of the cloud part. This is the accessible address of your FogFlow core services running in the cloud node.
- **external_hostip**: This is the external IP address, accessible for the cloud broker. It is useful when your edge node is behind NAT.
- **my_hostip**: Is the IP of your default docker bridge, which is the "docker0" network interface on your host.
- **site_id**: Is the user-defined ID for the edge Node. Broker and Worker IDs on that node will be formed according to this Site ID.
- **container_autoremove**: Is used to configure that the container associated with a task will be removed once its processing is complete.
- **start_actual_task**: Configures the Fogflow worker to include all those activities that are required to start or terminate a task or maintain a running task along with task configurations instead of performing the minimal effort. It is recommended to keep it true.
- **capacity**: Is the maximum number of docker containers that the FogFlow node can invoke. The user can set the limit by considering resource availability on a node.

To launch the edge deployment, navigate to the `deployment/edge` directory and run:

```bash
docker compose up -d
```

To stop the edge deployment:

```bash
docker compose down
```

## 2. Navigating the FogFlow Dashboard

Once your FogFlow cloud deployment is running, you can access the FogFlow dashboard through your web browser. The dashboard provides a comprehensive interface for managing operators, service toplogies, monitoring system status, and configuring data processing workflows.

### Accessing the Dashboard

Navigate to your FogFlow cloud node's IP address in your web browser:

```
http://localhost:80
```
>

> **Note**: In this case we use `localhost` because we are setting up this test scenario on our local PC. In production environments, the dashboard is provided by the FogFlow cloud node and you would need to use the corresponding cloud node's IP address and the port of your nginx configuration.

The dashboard will display the main FogFlow interface with several key sections:

- **System Management**: System status and monitoring information
- **Operator Registry**: Management interface for creating and configuring operators
- **Brokers**: NGSI broker status and configuration
- **Workers**: Edge worker status and capacity information
- **Service Topology**: Visual representation of your data processing workflows

### Key Dashboard Components

The FogFlow dashboard provides access to:

1. **Designer**: Manage FogFlow system
2. **Service Monitoring**: Real-time status of all FogFlow components
3. **Entity Management**: View and manage NGSI entities and their relationships
4. **Topology Visualization**: Visual representation of your data processing pipeline

### Step 1: System Management Panel

Navigate to the **System Management** panel to get an overview of your FogFlow system. This panel provides a comprehensive view of all system components and their status.

#### System Architecture Overview

The first section displays the FogFlow architecture diagram, showing how different components interact within the system:

![FogFlow Architecture](img/dashboard/arch.png)

#### Available Brokers

In the brokers section, you can see all registered brokers in your FogFlow deployment:

- **Cloud Broker**: The main NGSI broker running in the cloud node
- **Edge Brokers**: Available if you have deployed the edge node (optional for this tutorial)

![Available Brokers](img/dashboard/brokers.png)

#### Topology Master

The topology master section shows the master node managing service orchestration. In this tutorial, you'll see one master node running in the cloud:

![Topology Master](img/dashboard/master.png)

#### FogFlow Workers

The workers section displays all deployed FogFlow workers with their:

- **Location**: Geographic coordinates as specified in the config.json files
- **Capacity**: Maximum number of simultaneous tasks they can handle
- **Current Tasks**: Number of tasks currently executing

Following this tutorial, you'll observe two workers:
- Cloud worker (from cloud deployment)
- Edge worker (if edge deployment was performed)

![FogFlow Workers](img/dashboard/workers.png)

#### Data Entities

The entities section shows all data entities managed by FogFlow across all brokers. This provides visibility into the data flowing through your system:

![Data Entities](img/dashboard/entities.png)

### Step 2: Operator Registry Panel

Navigate to the **Operator Registry** panel to view and manage all registered operators in your FogFlow system.

#### Registered Operators Overview

When you first click on this panel, the system automatically registers predefined operators that are available for use. You'll see a list of all registered operators:

![Registered Operators](img/dashboard/operators.png)

**Note**: The first time you access this panel, the system registers operators by default, making them available for use throughout the system.


In this tutorial, we will focus on creating two specific operators for our IoT energy prediction use case:

1. **hvac-preprocessor**: Processes and aggregates HVAC device data to prepare the prediction request to estimate de actual energy consumption of all HVACs activated
2. **hvac-energy-predictor**: Applies machine learning models for energy consumption prediction based on the prediction request

#### Adding New Operators

At the top of the operators panel, you'll find the **Register** button, which allows you to add new operators to the system. This is where we'll register our custom HVAC operators for the tutorial.

Later in this tutorial, we will explain in detail how to add operators, specifically the custom operators created for this use case: **hvac-preprocessor** and **hvac-energy-predictor**.

### Step 3: Service Topology Panel

Navigate to the **Service Topology** panel to view and manage all registered service topologies in your FogFlow system.

#### Service Topologies Overview

In this panel, you can see all service topologies registered in the system, displayed in a table format:

![Service Topologies List](img/dashboard/service_topology_1.png)

**Note**: Similar to the operators panel, when you first click on the service topologies panel, the system automatically registers predefined service topologies that are available for use.

#### Service Topology Editor

You can click on any service topology to view and edit it in the topology editor:

![Service Topology Editor](img/dashboard/service_topology_7.png)

The editor provides a visual interface for designing and modifying service topologies, allowing you to define how operators are connected and how data flows through your system.

#### Service Intents

In addition to service topologies, you can also view service intents. In the left panel buttons, you'll find the service intents button that displays the list of available service intents:

![Service Intents](img/dashboard/service_topology_8.png)

Service intents define the desired state of your service topology and are used to deploy and manage your data processing workflows.

#### Creating Service Intents
#### What is a Service Intent?

A Service Intent defines how to trigger an existing service topology

You can create new service intents with specific parameters:

![Create Service Intent](img/dashboard/service_topology_9.png)

When creating a service intent, you need to configure the following parameters:

- **Topology**: Specifies the computation logic for which the intent object is triggered.

- **Priority**: Defines the priority level of all tasks in the topology, which will be utilized by edge nodes to decide how resource should be assigned to tasks.

- **Resource Usage**: Defines how a topology can use resources on edge nodes. It can either exclusive or inclusive. In an exclusive way means the topology will not share the resources with any task from other topologies. Whereas an inclusive topology will share the resources with any task from other topologies.
- **Objective**: For maximum throughput, minimum latency and minimum cost can be set for task assignment at workers. However, this feature is not fully supported yet, so User can ignore this. It can be set as "None" for now.
- **Geoscope**: Defines a geographical location where input streams should be selected. Geoscope can be selected as global value as well as can be set custom geoscopes.

Later in this tutorial, we will explain in detail how to create a service topology for the use case of this project.

### Step 4: Fog Function Panel

Navigate to the **Fog Function** panel to view and manage fog functions in your FogFlow system.

#### Fog Function Overview

Similar to the previous panels, when you first click on the fog functions panel, the system automatically loads the available fog functions:

![Fog Functions](img/dashboard/fog_function.png)

#### What is a Fog Function?

A Fog Function is a serverless fog computing capability provided by FogFlow. As illustrated in the figure below, Fog Function represents a common special case of the generic intent-based programming model in FogFlow:

![Fog Function Model](img/dashboard/fog_function_model.png)

**Fog Function Definition**: A fog function is associated with a simple service topology that includes only one task (a task is mapped to an operator in FogFlow) and a default intent that takes "global" as its geoscope. Therefore, when a fog function is submitted, its service topology will be triggered immediately once its required input data is available.

This makes fog functions ideal for simple, event-driven processing scenarios where you need immediate execution when specific data becomes available.

## 3. Creating Operators

Before implementing the service, we need to create the operators that will be used in our HVAC energy prediction system. This tutorial requires two operators:

- **hvac-preprocessor**: Processes raw HVAC and weather data to create prediction requests
- **hvac-energy-predictor**: Executes machine learning prediction on processed data

### Operator Development Guide

For detailed instructions on how to create these operators from templates, including:
- Choosing the appropriate programming language
- Modifying the function files with custom logic
- Building and deploying Docker images
- Complete code examples and explanations

Please refer to the comprehensive guide in this [README](operators.md).

### Quick Summary

The operators are already created and available as Docker images:
- **hvac-preprocessor**: [Docker Hub](https://hub.docker.com/r/juansanchez7456/hvac-preprocessor)
- **hvac-energy-predictor**: [Docker Hub](https://hub.docker.com/r/juansanchez7456/hvac-energy-predictor)

These operators will be registered in FogFlow in the next section to create our service topology.

## 4. Implementing the Service

In this section, we will go step by step through creating the service explained earlier, using the implemented operators, creating the service topology for our use case, and interacting with the FogFlow dashboard and its NGSI-LD API for entity creation and management.

### Step 1: Register the new Operators

First, since we have previously uploaded the operator implementations to the Docker registry (Docker Hub in our case), we now need to create the operators in the FogFlow system.

#### Creating the "hvac-preprocessor" Operator

We first create the operator with the name `hvac-preprocessor`. Remember that this is the initial step. 

![Create Operator](img/step_by_step/create_operator_1.png)

Next, we need to associate the Docker image that we uploaded earlier to Docker Hub with this operator in FogFlow. Once the operator is created, you need to add the image:
- In the operators list, you can see the created `hvac-preprocessor` operator in the last row. Click on "add images" and enter the Docker Hub image name for this operator and the tag (latest by default). Also select the hardware architecture type of this image and the operating system type. This is because the same operator can have multiple images for the same operator, thus supporting different types of nodes and architectures (in this example we will only use 1 image):

![Add Image to Operator](img/step_by_step/add_image_to_operator_1.png)

#### Creating the "hvac-energy-predictor" Operator

Similarly, we create the second operator with the name `hvac-energy-predictor`:

![Create Energy Predictor Operator](img/step_by_step/create_operator_2.png)

Once created, add the Docker image created in Docker Hub for this operator:

![Add Image to Energy Predictor Operator](img/step_by_step/add_image_to_operator_2.png)

Both operators have been created successfully and can be seen at the end of the operators table:

![Operators Created](img/step_by_step/operators_created.png)

### Step 2: Create Service Topology


Now that both operators are registered, we need to create a service topology that defines how these operators are connected and how data flows between them for our HVAC energy prediction use case.
![Final Topology](img/fogflow_training_arquitecture.png)


In FogFlow a service topology is defined as a graph of several operators. Each operator in the service topology is annotated with its inputs and outputs, which indicate their dependency to the other tasks in the same topology. Different from fog functions, a service topology is triggered on demand by a customized "intent" object.

The topology to create is shown in the following diagram:

![Final Topology](img/step_by_step/topology_final_to_submit.png)

This diagram shows the DAG (Directed Acyclic Graph) between different EntityStreams, Tasks, and the Shuffle component that orchestrates the data flow in our HVAC energy prediction system.

Now we will go step by step to see how to create this topology and its configurations.

#### Topology Editor

To create the service topology, we use the topology editor. By clicking the right mouse button, we can create Task, EntityStream, or Shuffle components:

![Topology Editor](img/step_by_step/topology_click.png)


- **Task**: Is used to define the fog function name and the processing logic (or operator). A task has input and output streams.

- **EntityStream**: Is the input data element which can be linked with a function Task as its input data stream.

- **Shuffling element**: Serves as a connector between two tasks such that output of a task is the input for the shuffle element and same is forwarded by Shuffle to another task (or tasks) as input.

#### Creating the HVAC Preprocessing Task

Now we continue by creating the Task related to hvac-preprocessing, which is linked to the operator we created earlier `hvac-preprocessor`:

![Create HVAC Preprocessing Task](img/step_by_step/topology_task1.png)

In the task configuration:
- In the **Selector**, select the operator we created (`hvac-preprocessor`)
- In **Outputs**, specify the EntityType that is generated by this operator, in this case `PredictionRequest`

#### Creating the HVAC Energy Prediction Task

Similarly, we create the Task for hvac energy prediction, which is linked to the `hvac-energy-predictor` operator:

![Create HVAC Energy Prediction Task](img/step_by_step/topology_task2.png)

In the task configuration:
- In the **Selector**, select the operator we created (`hvac-energy-predictor`)
- In **Outputs**, specify the EntityType that is generated by this operator, in this case `PredictionResult`

#### Creating the HVACDevice EntityStream

Now we create the EntityStream related to HVACDevice:

![Create HVACDevice EntityStream](img/step_by_step/topology_entitystream_1.png)

In the EntityStream configuration, we specify the entity type as `HVACDevice`. The configuration parameters are:

- **Selected Type**: Is used to define the entity type of input stream that will feed the next component linked
- **Selected Attributes**: For the selected entity type, which entity attributes are required by your fog function; "all" means to get all entity attributes
- **Group By**: Should be one of the selected entity attributes, which defines the granularity of the connected task. For the HVACDevice EntityStream, the Group By is set to the EntityType for the granularity of the task, meaning one instance for each EntityType
- **Scoped**: Tells if the Entity data are location-specific or not. True indicates that location-specific data are recorded in the Entity and False is used in case of broadcasted data, for example, some rule or threshold data that holds true for all locations, not for a specific location

#### Creating the WeatherStation EntityStream

Similarly, we create the EntityStream for WeatherStation:

![Create WeatherStation EntityStream](img/step_by_step/topology_entitystream_2.png)

In this case, the Group By is set to "ALL" because you want all instances of the task to receive this information, as it is necessary for all of them.

#### Connecting EntityStreams to the HVAC Preprocessor Task

Now we link both EntityStreams (HVACDevice and WeatherStation) to the hvac-preprocessor task:

![Connect EntityStreams to Task](img/step_by_step/topology_entitystream_conexion.png)

#### Connecting Both Tasks with Shuffle Element

Now we need to connect both tasks. For this, we can use a Shuffle element:

**Shuffling element**: Serves as a connector between two tasks such that output of a task is the input for the shuffle element and same is forwarded by Shuffle to another task (or tasks) as input.

Since the output of HVAC-preprocessing is a PredictionRequest entity and we want to execute one instance of the prediction task for each request, we set the Shuffle with Group By to "entityID":

![Configure Shuffle Element](img/step_by_step/topology_shuffle_1.png)

The final result should look like the topology we showed earlier:

![Final Topology](img/step_by_step/topology_final_to_submit.png)

To create it, you need to click on "Generate Topology".

### Step 3: Create Service Intent

Once developers submit a specified service topology and the implemented operators, the service data processing logic can be triggered by following two steps:

1. Sending a high level intent object which breaks the service topology into separate tasks
2. Providing Input Streams to the tasks of that service topology.

The intent object is sent using the fogflow dashboard with the following properties:

- **Topology**: Specifies which topology the intent object is meant for.
- **Priority**: Defines the priority level of all tasks in your topology, which will be utilized by edge nodes to decide how resources should be assigned to the tasks.
- **Resource Usage**: Defines how a topology can use resources on edge nodes. Sharing in an exclusive way means the topology will not share the resources with any task from other topologies. The other way is inclusive one.
- **Objective**: Of maximum throughput, minimum latency and minimum cost can be set for task assignment at workers.
- **Geoscope**: Is a defined geographical area where input streams should be selected. Global as well as custom geoscopes can be set.

![Create Service Intent](img/step_by_step/intent_create.png)

FogFlow topology master will now be waiting for input streams for the tasks contained in the service topology. As soon as context data are received, which fall within the scope of the intent object, tasks are launched on the nearest workers.

## 5. Perform service execution by creating Input Streams for the Use Case

At this stage, the HVAC energy prediction service has already been created in FogFlow with the registered service topology and the intent has been submitted. Therefore, the only remaining step for service execution is to ensure that the required input streams are available. This means there need to be active HVACDevice entities (devices turned ON) and relevant weather information provided via WeatherStation entities. Once these entities are present in the system, the service will be automatically triggered as per the defined topology and intent.


Now we need to create the input data streams that will trigger our HVAC energy prediction service. This involves creating NGSI entities that represent HVAC devices and weather stations, which will feed data into our service topology.

> **Important**: As defined in the service topology, both input streams (WeatherStation and HVACDevice) are required to launch the first task of hvac-preprocessing. The service will only start processing when both types of entities are available in the system.


### Creating the first HVAC device -> turned ON

We will create the first HVAC device entity with the status attribute set to "ON", indicating that the device is turned on and operational.

```bash
curl --location 'http://localhost/ngsi-ld/v1/entityOperations/upsert' \
--header 'Content-Type: application/json' \
--data-raw '[
    {
        "@context": "https://uri.etsi.org/ngsi-ld/v1/ngsi-ld-core-context.jsonld",
        "type": "HVACDevice",
        "id": "HVACDevice.Pleiades.01",
        "location": {
            "type": "GeoProperty",
            "value": {
                "coordinates": [
                    -1.1733426789879309,
                    38.02414178445492
                ],
                "type": "Point"
            }
        },
        "status": {
            "type": "Property",
            "value": "ON"
        },
        "temperature_setpoint": {
            "type": "Property",
            "value": 19
        },
        "indoor_temp": {
            "type": "Property",
            "value": 22
        }
       
    }
]'
```

In the following image, we can observe the created entity:

![img/step_by_step/running_0_create_HVAC1.png](img/step_by_step/running_0_create_HVAC1_v2.png)

As mentioned previously, for the first task of the service to be launched (i.e., the hvac-preprocessor operator), both EntityStream inputs of HVACDevice and WeatherStation are necessary to prepare the resulting PredictionRequest by the operator. Therefore, as observed in the image below, no tasks have been executed yet.

![img/step_by_step/running_1_no_tasks_yet.png](img/step_by_step/running_1_no_tasks_yet.png)

### Creating Weather Station Entity

Now, let's create a weather station entity with environmental data:

```bash
curl --location 'http://localhost/ngsi-ld/v1/entityOperations/upsert' \
--header 'Content-Type: application/json' \
--data-raw '[
    {
        "@context": "https://uri.etsi.org/ngsi-ld/v1/ngsi-ld-core-context.jsonld",
        "type": "WeatherStation",
        "id": "WeatherStation.Pleiades.01",
        "location": {
            "type": "GeoProperty",
            "value": {
                "coordinates": [
                    -1.1733426789879309,
                    38.02414178445492
                ],
                "type": "Point"
            }
        },
        "external_humidity": {
            "type": "Property",
            "value": 45
        },
        "external_temperature": {
            "type": "Property",
            "value": 30
        },
        "solar_radiation": {
            "type": "Property",
            "value": 400
        }
       
    }
]'
```

The following image shows the created entities: the first HVAC device turned ON and the Weather Station:

![img/step_by_step/running_2_create_weather_station.png](img/step_by_step/running_2_create_weather_station_v2.png)

Additionally, we can observe **two more entities**: the **PredictionRequest** and the **PredictionResult**. 

> Who created them? The answer is that they were created by the **tasks of the service topology**, being the outputs of the operators that compose it. This means the HVAC energy prediction service is now **running successfully**!

If we go to the tasks section, we can observe the two tasks that are now active:

![img/step_by_step/running_3_tasks.png](img/step_by_step/running_3_tasks.png)

As we can observe in the entity **PredictionResult.HVACPredictionResult.01**, the estimated consumption is **<span style="color: green; font-weight: bold; font-size: 1.2em;">3.562 kWh</span>**.

For now, we only have one HVAC device turned ON. Let's turn on two more HVAC devices:















```bash
curl --location 'http://localhost/ngsi-ld/v1/entityOperations/upsert' \
--header 'Content-Type: application/json' \
--data-raw '[
    {
        "@context": "https://uri.etsi.org/ngsi-ld/v1/ngsi-ld-core-context.jsonld",
        "type": "HVACDevice",
        "id": "HVACDevice.Pleiades.02",
        "location": {
            "type": "GeoProperty",
            "value": {
                "coordinates": [
                    -1.1733426789879309,
                    38.02414178445492
                ],
                "type": "Point"
            }
        },
        "status": {
            "type": "Property",
            "value": "ON"
        },
        "temperature_setpoint": {
            "type": "Property",
            "value": 21
        },
        "indoor_temp": {
            "type": "Property",
            "value": 26
        }
       
    }
]'
```

```bash
curl --location 'http://localhost/ngsi-ld/v1/entityOperations/upsert' \
--header 'Content-Type: application/json' \
--data-raw '[
    {
        "@context": "https://uri.etsi.org/ngsi-ld/v1/ngsi-ld-core-context.jsonld",
        "type": "HVACDevice",
        "id": "HVACDevice.Pleiades.03",
        "location": {
            "type": "GeoProperty",
            "value": {
                "coordinates": [
                    -1.1733426789879309,
                    38.02414178445492
                ],
                "type": "Point"
            }
        },
        "status": {
            "type": "Property",
            "value": "ON"
        },
        "temperature_setpoint": {
            "type": "Property",
            "value": 22
        },
        "indoor_temp": {
            "type": "Property",
            "value": 25
        }
       
    }
]'
```

The devices have now been created. The following image shows them:

![img/step_by_step/running_5_createON_HVAC3.png](img/step_by_step/running_5_createON_HVAC3_v2.png)

Now we can see that the consumption has increased, since the number of HVACs has increased and the prediction has been recalculated again with the updates.

## Understanding the Flow

Let's explain the flow to understand what is happening and how this occurs:

### 1. **Data Ingestion**
- HVAC devices and weather stations send real-time data to FogFlow
- Each entity (HVACDevice, WeatherStation) contains relevant attributes for energy prediction

### 2. **Service Topology Execution**
- When both input streams (HVACDevice + WeatherStation) are available, the service topology is triggered
- The **hvac-preprocessor** operator processes the incoming data and creates a **PredictionRequest**:
  - Performs a count of all HVACs that are turned ON
  - Calculates the average internal temperature of rooms with active HVACs
  - Calculates the average setpoints of these active HVACs
  - Consumes weather station information (humidity, temperature, and solar radiation)
  - With this aggregated and processed information, it prepares the PredictionRequest that will be consumed by the **hvac-energy-predictor** operator, which contains the prediction model and needs the information aggregated and processed in this specific format
- The **hvac-predictor** operator receives the PredictionRequest and generates a **PredictionResult**

### 3. **Dynamic Scaling**
- As new HVAC devices are added (turned ON), the system automatically detects the changes
- The service topology recalculates predictions for all active devices
- This demonstrates FogFlow's ability to handle dynamic environments in real-time

### 4. **Real-time Processing**
- The entire pipeline processes data in real-time
- Predictions are updated automatically when input data changes
- No manual intervention is required for scaling or recalculation


