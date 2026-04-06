import paho.mqtt.client as mqtt
import json
import time
import random
from datetime import datetime

BROKER = "localhost"
PORT = 1883

client = mqtt.Client()
client.connect(BROKER, PORT, 60)
client.loop_start()


def publish(topic, payload):
    client.publish(topic, json.dumps(payload))
    print(f"[SEND] {topic} -> {payload}")


def process_workcenter(product_id, workcenter, ideal_cycle=5.0, variance=0.3, reject_rate=1):
    publish(f"mes/wc/{workcenter}", {
        "timestamp": datetime.now().isoformat(),
        "product_id": product_id,
        "workcenter": workcenter,
        "status": "start"
    })

    cycle_time = round(random.uniform(
        ideal_cycle - variance,
        ideal_cycle + variance
    ), 2)

    time.sleep(cycle_time)

    result = random.choices(
        ["ok", "ng"],
        weights=[100 - reject_rate, reject_rate]
    )[0]

    publish(f"mes/wc/{workcenter}", {
        "timestamp": datetime.now().isoformat(),
        "product_id": product_id,
        "workcenter": workcenter,
        "status": "done",
        "result": result,
        "cycle_time": cycle_time,
        "ideal_cycle_time": ideal_cycle
    })

    return result


while True:
    product_id = random.randint(1000, 9999)
    print(f"\n=== START PRODUCT {product_id} ===")

    workcenters = [
        "Conveyor1",
        "ArmRobot",
        "AGV",
        "Conveyor2",
        "Delta",
    ]

    final_result = "ok"

    for wc in workcenters:
        result = process_workcenter(
            product_id,
            wc,
            ideal_cycle=5.0,
            variance=0.2, 
            reject_rate=1  
        )

        if result == "ng":
            final_result = "ng"
            break

    publish("mes/product", {
        "timestamp": datetime.now().isoformat(),
        "product_id": product_id,
        "status": "complete",
        "result": final_result
    })

    print(f"=== PRODUCT {product_id} COMPLETE ({final_result}) ===\n")

    time.sleep(1) 