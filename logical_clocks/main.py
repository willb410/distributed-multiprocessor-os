import json
import sys
import time
from concurrent import futures
from multiprocessing import Process, Queue
from typing import Any

import grpc

import Branch
import Customer
import bank_pb2_grpc


def _run_server(inp: dict[str, Any], branch_ids: list[int], queue):
    '''
    Start a new server, should run in a new process

    Parameters
    ----------
    inp : dict[str, Any]
    Input information for defining a new server process
        Must include the following structure:
        {
        "id": <unique server ID>,
        "type": "branch",
        "balance": <integer for initial starting balance>
        }
    branch_ids : list[int]
        IDs for all other branches
        Used for propagation
    queue : Queue
        Queue object for storing events that occured in the server
    '''
    server = grpc.server(futures.ThreadPoolExecutor(), options=(('grpc.so_reuseport', 1),),)
    bank_pb2_grpc.add_BranchServicer_to_server(Branch.Branch(inp['id'], inp['balance'], branch_ids, queue), server)
    server.add_insecure_port(f"localhost:{50050 + int(inp['id'])}")
    server.start()
    server.wait_for_termination()

def _run_client(inp: dict[str, Any], queue: Queue):
    '''
    Start a new client, should run in a new process

    Parameters
    ----------
    inp : dict[str, Any]
        Input information for defining a new client process
        Must include the following structure:
        {
            "id": <unique client ID>,
            "type": "customer",
            "customer-requests": [
                {
                    "customer-request-id": <unique event ID>,
                    "interface": <"withdraw" | "deposit">,
                    "money": <integer for balance change>
                }
        }
    queue : Queue
        Queue object for storing events that occured in the client
    '''
    client = Customer.Customer(inp['id'], inp['customer-requests'], queue)
    client.executeEvents()


def main(input_path: str):
    '''
    Runs bank application, processing events from input file

    Parameters
    ----------
    input_path : str
        Path to input JSON file
    '''
    out1, out2, out3 = [], [], []

    # Load input
    with open(input_path, 'r') as f:
        test_input = json.load(f)
    
    # Initialize message queues
    queues = {inp['id']: Queue() for inp in test_input}

    # Get list of branch ids
    branch_ids = [inp['id'] for inp in test_input if inp['type'] == 'branch']
    
    # Initialize servers and clients
    server_workers, client_workers = [], []
    for inp in test_input:
        if inp['type'] == 'branch':
            out2.append({'id': inp['id'], 'type': 'branch', 'events': []})
            server_workers.append(
                Process( # Process must be forked before starting gRPC servers
                    target=_run_server, args=(inp, branch_ids, queues[inp['id']])
                    )
                )
        elif inp['type'] == 'customer':
            out1.append({'id': inp['id'], 'type': 'customer', 'events': []})
            client_workers.append(
                Process(
                    target=_run_client, args=(inp, queues[inp['id']])
                )
            )
            
    # Run servers and clients
    [worker.start() for worker in server_workers]
    time.sleep(1) # Give servers time to init
    for worker in client_workers:
        time.sleep(1) # Give clients time to finish before next one starts
        worker.start()
    [worker.join() for worker in client_workers]

    # Part 3 Messages
    for id, queue in queues.items():
        while not queue.empty():
            out3.append({'id': id} | queue.get())
    out3 = sorted(out3, key=lambda o: (o['customer-request-id'], o['logical_clock']))

    # Part 1 and 2 Messages
    for out in out3:
        id = int(out['id'])-1
        if 'event_sent from customer' in out['comment']:
            out1[id]['events'].append(out)
        else:
            out2[id]['events'].append(out)

    # Output messages to disk
    out_full = {'Part 1': out1, 'Part 2': out2, 'Part 3': out3}
    with open('./output.json', 'w') as f:
        json.dump(out_full, f, indent=1)


if __name__ == '__main__':
    input_path = sys.argv[1] if len(sys.argv) > 1 else './test_input.json'
    for i, arg in enumerate(sys.argv):
        if arg in ['-p', '--path']:
            input_path = sys.argv[i+1]
    main(input_path)