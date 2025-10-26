//  define global variables or include third-party libraries (notice that the library must be specified in the package.json file as well)
const activeHVACDevices = new Map();
let weatherData = null;
//
//  contextEntity: the received entities
//  publish, query, and subscribe are the callback functions for your own function to interact with the assigned nearby broker
//      publish:    publish the generated entity, which could be a new entity or the update of an existing entity
//      query:      query addtional information from the assigned nearby broker
//      subscribe:  subscribe addtional infromation from the assigned nearby broker
//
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

    console.log(`Active HVAC count: ${hvacCount}`);
    console.log(`Average indoor temperature: ${avgIndoor.toFixed(2)}`);
    console.log(`Average temperature setpoint: ${avgSetpoint.toFixed(2)}`);
    console.log('Device details:');
    console.log(activeHVACDevices);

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
    












    // ============================== publish ======================================================
    
    // if you need to publish the generated result, please refer to the following example    
    
    /*
    var updateEntity = {};
    updateEntity.entityId = {
           id: "Twin.Home.0001",
           type: 'Home',
           isPattern: false
    };	    	
    updateEntity.attributes = {};	 
    updateEntity.attributes.city = {type: 'string', value: 'Heidelberg'};                
    
    updateEntity.metadata = {};    
    updateEntity.metadata.location = {
        type: 'point',
        value: {'latitude': 33.0, 'longitude': -1.0}
    };        
   	
    publish(updateEntity);
    console.log("publish: ", updateEntity);		                
    */

    
    // ============================== query ======================================================
    
    // if you want to query addtional information from the assigned nearby broker, please refer to the following example
    
    /*
    var queryReq = {}
    queryReq.entities = [{type:'PublicSite', isPattern: true}];    
    var handleQueryResult = function(entityList) {
        for(var i=0; i<entityList.length; i++) {
            var entity = entityList[i];
            console.log('===============' + i + '===================');
            console.log(entity);   
        }
    }  
    
    query(queryReq, handleQueryResult);
    */
    
    
    // ============================== subscribe ======================================================
    
    // if you want to subscribe addtional infromation from the assigned nearby broker, please refer to the following example

    /*
    var subscribeCtxReq = {};    
    subscribeCtxReq.entities = [{type: 'Home', isPattern: true}];
    subscribeCtxReq.attributes = ['alert'];        
    //subscribeCtxReq.restriction = {scopes: [{scopeType: 'stringQuery', scopeValue: 'geohash='+contextEntity.attributes.geohash.value}]}        	
    
    subscribe(subscribeCtxReq);     
    */
	
};

