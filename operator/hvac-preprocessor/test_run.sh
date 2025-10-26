

export myport=9000
export adminCfg='[{"command":"CONNECT_BROKER","brokerURL":"http://jsv.inf.um.es/ngsi10"},{"command":"SET_REFERENCE","url":"http://localhost:9000/notify"},{"command":"SET_OUTPUTS","id":"Output.Entity.001","type":"HVACResult"}]'
node main.js