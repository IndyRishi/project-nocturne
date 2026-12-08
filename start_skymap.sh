#!/bin/bash

cd /home/indyrishi || exit

source /home/indyrishi/sqmenv/bin/activate

python3 /home/indyrishi/server.py &
python3 /home/indyrishi/sqm.py