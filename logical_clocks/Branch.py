from multiprocessing import Queue
from typing import Literal

import grpc
import bank_pb2
import bank_pb2_grpc


class Branch(bank_pb2_grpc.BranchServicer):

    def __init__(self, id: int, balance: int, branches: list[int], queue: Queue):
        '''
        Server that receives requests from the client and propagates balance changes to other branches

        Parameters
        ----------
        id : int
            ID for this branch
            Should have client customer with matching ID
        balance : int
            Initial balance amount
        branches : list[int]
            List of IDs for other branches to synchronize
            with if the balance on this server is updated
        queue : Queue
            Queue object for storing events that occured that may be passed to another process
        '''
        self.id = id # Branch ID
        self.balance = balance # Branch balance
        self.branches = branches # Process IDs of the branches
        self.stubList: bank_pb2_grpc.BranchStub = [] # Stubs to communicate with branches
        self.recvMsg = [] # received messages used for debugging purpose
        self.clock = 0
        self.queue = queue

        # Get branch stubs
        temp_branches = []
        for branch_id in self.branches:
            if branch_id == self.id: continue # Avoid sending message to self
            channel = grpc.insecure_channel(f"localhost:{50050 + int(branch_id)}")
            self.stubList.append(bank_pb2_grpc.BranchStub(channel))
            temp_branches.append(branch_id)
        self.branches = temp_branches # Update branch list to remove self
        

    def MsgDelivery(self, request, context):
        ''' Process requests sent from clients, allows propagation '''
        return self._Process(request, propagate=True)
    
    def MsgPropagation(self, request, context):
        ''' Process requests sent from other branches, does not allow propagation '''
        return self._Process(request, propagate=False)
    
    def _Process(self, request, propagate: bool):
        '''
        Process all requests and returns response to the requesting process

        Parameters
        ----------
        request
            Requesting object
        propagate : bool
            Propagate balance change to all other branch servers
            Indicates that this request was sourced from a client if True

        Returns
        -------
        Response to process that sent the request
        '''
        # Update clock
        self.clock = max(self.clock, request.clock) + 1
        
        # Save message from customer
        self.queue.put({
            'customer-request-id': request.id,# if propagate else request.proc_id, 
            'logical_clock': self.clock, 
            'interface': f"{'propagate_' if not propagate else ''}{request.interface}", 
            'comment': f"event_recv from {'customer' if propagate else 'branch'} {request.proc_id}"
        })
        
        result = 'success'
        if request.interface == 'query':
            pass # Nothing to update
        elif request.interface == 'deposit':
            self.balance += request.amount
        elif request.interface == 'withdraw':
            self.balance -= request.amount
        else: # Invalid interface received
            result = 'fail'

        # Propagate
        if propagate and result == 'success' and request.interface != 'query':
            result = self._Propagate(request)
        
        return bank_pb2.MsgResponse(id=request.id, result=result, balance=self.balance)
    
    def _Propagate(self, request) -> Literal['success', 'fail']:
        '''
        Send balance change request to other branches

        Parameters
        ----------
        request
            Request object that was initially sent to this branch for balance update

        Returns
        -------
        Literal['success', 'fail']
            Success if all other branches properly updated, otherwise fails
        '''
        result = 'success'
        for i, stub in enumerate(self.stubList):
            self.clock += 1 # Step clock
            self.queue.put({ # Save message for sending propagation
                'customer-request-id': request.id, 
                'logical_clock': self.clock, 
                'interface': f"propagate_{request.interface}", 
                'comment': f"event_sent to branch {self.branches[i]}"
            })

            resp = stub.MsgPropagation(bank_pb2.MsgRequest(
                id=request.id,
                interface=request.interface,
                amount=request.amount,
                clock=self.clock,
                proc_id=self.id
            ))
            result = 'fail' if resp.result == 'fail' else result
        return result
