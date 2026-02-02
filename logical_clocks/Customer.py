import time
from multiprocessing import Queue
from typing import Any

import grpc
import bank_pb2
import bank_pb2_grpc


class Customer:

    def __init__(self, id: int, events: list[dict[str, Any]], queue: Queue):
        '''
        Client that sends requests to servers
        Updates or requests to see current balance

        Parameters
        ----------
        id : int
            ID for this customer
            A branch that this client will message should have a matching ID
        events : list[dict[str, Any]]
            List of events from input file
        queue : Queue
            Queue object for storing events that occured that may be passed to another process
        '''
        self.channel = grpc.insecure_channel(f"localhost:{50050 + int(id)}")
        self.id = id # unique ID of the Customer
        self.events = events # events from the input
        # self.recvMsg = list() # a list of received messages used for debugging purpose
        self.stub = self.createStub() # pointer for the stub
        
        self.clock = 0
        self.local_events = [] # Events that took place within customer process
        self.queue = queue

    def createStub(self) -> bank_pb2_grpc.BranchStub:
        ''' Create the stub '''
        return bank_pb2_grpc.BranchStub(self.channel)

    def executeEvents(self, delay_query: bool=False):
        '''
        Send all added events to servers

        Parameters
        ----------
        delay_query : bool, optional
            Sleep for 3 seconds before executing queries
            Gives servers time to propagate previous changes
            Not strictly necessary as server sourcing propagation
            waits for propagation to finish before replying to client, by default False
        '''
        for ev in self.events:
            if delay_query and ev['interface'] == 'query': time.sleep(3)

            self.clock += 1 # Step on request send

            # Events sent from this process
            self.queue.put({
                'customer-request-id': ev['customer-request-id'],
                'logical_clock': self.clock, 
                'interface': ev['interface'], 
                'comment': f"event_sent from customer {self.id}"
            })

            self.stub.MsgDelivery(bank_pb2.MsgRequest(
                id=ev['customer-request-id'], 
                interface=ev['interface'], 
                amount=ev.get('money'), # Sends 0 if None
                clock=self.clock,
                proc_id=self.id
            ))