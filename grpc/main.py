import json
import multiprocessing
import sys
import time
from concurrent import futures

import grpc

import Branch
import Customer
import bank_pb2_grpc


def _run_server(bind_address: str, branch_id: int, balance: int, branch_ids: list[int]):
    '''
    Start a new server, should run in a new process

    Parameters
    ----------
    bind_address : str
        Port to bind the server to
    branch_id : int
        ID for this branch
        Should have corresponding customer with the same ID
    balance : int
        Initial balance
    branch_ids : list[int]
        IDs for all other branches
        Used for propagation
    '''
    options = (('grpc.so_reuseport', 1),)

    server = grpc.server(
        futures.ThreadPoolExecutor(),
        options=options,
    )
    bank_pb2_grpc.add_BranchServicer_to_server(Branch.Branch(branch_id, balance, branch_ids), server)
    server.add_insecure_port(bind_address)
    server.start()
    server.wait_for_termination()

def main(input_path: str):
    '''
    Runs bank application, processing events from input file

    Parameters
    ----------
    input_path : str
        Path to input JSON file
    '''
    # Load input
    with open(input_path, 'r') as f:
        test_input = json.load(f)

    # Get list of branch ids
    branch_ids = [inp['id'] for inp in test_input if inp['type'] == 'branch']

    # Initialize servers        
    workers = []
    for inp in test_input:
        if inp['type'] != 'branch': continue
        bind_address = f"localhost:{50050 + int(inp['id'])}"
        worker = multiprocessing.Process( # Process must be forked before starting gRPC servers
            target=_run_server, args=(bind_address, inp['id'], inp['balance'], branch_ids)
        )
        worker.start()
        workers.append(worker)
    time.sleep(1) # Give servers time to init

    # Run clients
    out = []
    for inp in test_input:
        if inp['type'] != 'customer': continue
        client = Customer.Customer(inp['id'], inp['events'])
        client.executeEvents()
        out.append({'id': client.id, 'recv': client.recvMsg})

    with open('./output.json', 'w') as f:
        json.dump(out, f, indent=1)


if __name__ == '__main__':
    input_path = sys.argv[1] if len(sys.argv) > 1 else './test_input.json'
    for i, arg in enumerate(sys.argv):
        if arg in ['-p', '--path']:
            input_path = sys.argv[i+1]
    main(input_path)