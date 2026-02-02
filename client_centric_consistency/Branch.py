from typing import Literal

import grpc
import bank_pb2
import bank_pb2_grpc


class Branch(bank_pb2_grpc.BranchServicer):

    def __init__(self, id: int, balance: int, branches: list[int]):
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
        '''
        self.id = id # Branch ID
        self.balance = balance # Branch balance
        self.branches = branches # Process IDs of the branches
        self.stubList: bank_pb2_grpc.BranchStub = [] # Stubs to communicate with branches
        self.recvMsg = [] # received messages used for debugging purpose
        self.writeset = {} # All writes that were performed on this branch

        # Get branch stubs
        for branch_id in self.branches:
            if branch_id == self.id: continue # Avoid sending message to self
            channel = grpc.insecure_channel(f"localhost:{50050 + int(branch_id)}")
            self.stubList.append(bank_pb2_grpc.BranchStub(channel))
        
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

        Returns
        -------
        Response to process that sent the request
        '''
        # Process any missing writes and add to writeset
        if propagate: # Skip for branch-branch comm
            for id, amount in request.writeset.items():
                if self.writeset.get(id) is None:
                    self.balance += int(amount)
                    self.writeset[id] = amount

        result = 'success'
        key = max([int(k) for k in self.writeset]) + 1 if self.writeset else 0
        if request.interface == 'query':
            pass # Nothing to update
        elif request.interface == 'deposit':
            self.balance += request.amount
            self.writeset[str(key)] = request.amount
        elif request.interface == 'withdraw':
            self.balance -= request.amount
            self.writeset[str(key)] = -request.amount
        else: # Invalid interface received
            result = 'fail'

        # Propagate
        if propagate and result == 'success' and request.interface != 'query':
            result = self._Propagate(request)
        
        return bank_pb2.MsgResponse(id=request.id, result=result, balance=self.balance, writeset=self.writeset)
    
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
        for stub in self.stubList:
            resp = stub.MsgPropagation(bank_pb2.MsgRequest(
                id=request.id,
                interface=request.interface,
                amount=request.amount,
                writeset=self.writeset
            ))
            result = 'fail' if resp.result == 'fail' else result
        return result
