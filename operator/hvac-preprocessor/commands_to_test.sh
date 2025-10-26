#start a container for test
# docker run -p 5000:5000 juansanchez7456/hvac-energy-predictor:0.0.1


# #configurate
# #### in localhost
# curl -X POST "http://localhost:5000/admin" -d @config_localhost.json --header "Content-Type:application/json" --header "Accept:application/json"

# #### in docker container
# curl -X POST "http://localhost:5000/admin" -d @config_dockercontainer.json --header "Content-Type:application/json" --header "Accept:application/json"

# #issue a subscription to get the input data
# curl -X POST "http://localhost/ngsi10/subscribeContext" -d @subscription.json --header "Content-Type:application/json" --header "Accept:application/json"
