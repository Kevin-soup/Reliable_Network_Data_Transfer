from segment import Segment


# #################################################################################################################### #
# RDTLayer                                                                                                             #
#                                                                                                                      #
# Description:                                                                                                         #
# The reliable data transfer (RDT) layer is used as a communication layer to resolve issues over an unreliable         #
# channel.                                                                                                             #
#                                                                                                                      #
# #################################################################################################################### #


class RDTLayer(object):
    # ################################################################################################################ #
    # Class Scope Variables.                                                                                            #
    #                                                                                                                  #
    # ################################################################################################################ #
    DATA_LENGTH = 4 # in characters                     # The length of the string data that will be sent per packet...
    FLOW_CONTROL_WIN_SIZE = 15 # in characters          # Receive window size for flow-control


    # ################################################################################################################ #
    # __init__()                                                                                                       #
    #                                                                                                                  #
    # ################################################################################################################ #
    def __init__(self):
        self.sendChannel = None
        self.receiveChannel = None
        self.dataToSend = ''
        self.currentIteration = 0

        # Sender.
        self.starting_pointer = 0
        self.moving_pointer = 0
        self.countSegmentTimeouts = 0
        self.timestamp = 0

        # Receiver.
        self.dataReceived = ""
        self.segment_sequence = 0

    # ################################################################################################################ #
    # setSendChannel()                                                                                                 #
    #                                                                                                                  #
    # Description:                                                                                                     #
    # Called by main to set the unreliable sending lower-layer channel.                                                 #
    #                                                                                                                  #
    # ################################################################################################################ #
    def setSendChannel(self, channel):
        self.sendChannel = channel

    # ################################################################################################################ #
    # setReceiveChannel()                                                                                              #
    #                                                                                                                  #
    # Description:                                                                                                     #
    # Called by main to set the unreliable receiving lower-layer channel.                                               #
    #                                                                                                                  #
    # ################################################################################################################ #
    def setReceiveChannel(self, channel):
        self.receiveChannel = channel

    # ################################################################################################################ #
    # setDataToSend()                                                                                                  #
    #                                                                                                                  #
    # Description:                                                                                                     #
    # Called by main to set the string data to send.                                                                    #
    #                                                                                                                  #
    # ################################################################################################################ #
    def setDataToSend(self,data):
        self.dataToSend = data

    # ################################################################################################################ #
    # getDataReceived()                                                                                                #
    #                                                                                                                  #
    # Description:                                                                                                     #
    # Called by main to get the currently received and buffered string data, in order.                                  #
    #                                                                                                                  #
    # ################################################################################################################ #
    def getDataReceived(self):
        return self.dataReceived

    # ################################################################################################################ #
    # processData()                                                                                                    #
    #                                                                                                                  #
    # Description:                                                                                                     #
    # "timeslice". Called by main once per iteration.                                                                   #
    #                                                                                                                  #
    # ################################################################################################################ #
    def processData(self):
        self.currentIteration += 1
        self.processSend()
        self.processReceiveAndSendRespond()

    # ################################################################################################################ #
    # processSend()                                                                                                    #
    #                                                                                                                  #
    # Description:                                                                                                     #
    # Manages Segment sending tasks.
    #
    # Citation for the following method:
    # Date: 2/20/2026
    # Type: Source code
    # Adapted from textbook:
    # Kurose and Ross, (2021). Computer Networking: A Top-Down Approach (8th ed., Section 3.5.4). Pearson.                                                                                                                 #
    #                                                                                                                  #
    # ################################################################################################################ #
    def processSend(self):

        # CHECK ACKNOWLEDGMENT TIME OUT.
        if self.starting_pointer < self.moving_pointer:
            if (self.currentIteration - self.timestamp) > 3:
                self.moving_pointer = self.starting_pointer
                self.countSegmentTimeouts += 1

        # SEND SEGMENTS IN SLIDING WINDOW.
        while ((self.moving_pointer + RDTLayer.DATA_LENGTH - self.starting_pointer) < RDTLayer.FLOW_CONTROL_WIN_SIZE
               and self.moving_pointer < len(self.dataToSend)):

            segmentSend = Segment()

            # The seqnum is the sequence number for the segment (in character number, not bytes).
            seqnum = str(self.moving_pointer)

            # The data is just part of the entire string that you are trying to send.
            data = self.dataToSend[self.moving_pointer: self.moving_pointer + RDTLayer.DATA_LENGTH]

            # Display sending segment
            segmentSend.setData(seqnum,data)
            print("Sending segment: ", segmentSend.to_string())

            # Use the unreliable sendChannel to send the segment.
            self.sendChannel.send(segmentSend)

            # Update timestamp when a segment is sent.
            if self.moving_pointer == self.starting_pointer:
                self.timestamp = self.currentIteration

            # Increment counters.
            self.moving_pointer += RDTLayer.DATA_LENGTH

    # ################################################################################################################ #
    # processReceive()                                                                                                 #
    #                                                                                                                  #
    # Description:                                                                                                     #
    # Manages Segment receive tasks.                                                                                    #
    #                                                                                                                  #
    # Citation for the following method:
    # Date: 2/20/2026
    # Type: Source code
    # Adapted from textbook:
    # Kurose and Ross, (2021). Computer Networking: A Top-Down Approach (8th ed., Section 3.5.4). Pearson.
    #
    # ################################################################################################################ #
    def processReceiveAndSendRespond(self):
        segmentAck = Segment()                  # Segment acknowledging packet(s) received
        data_sent = False

        # This call returns a list of incoming segments.
        listIncomingSegments = self.receiveChannel.receive()

        for each_segment in listIncomingSegments:

            # CHECK DATA INTEGRITY.
            if each_segment.checkChecksum():

                # RECEIVER GETS DATA.
                if int(each_segment.seqnum) != -1:
                    data_sent = True

                    # Append data.
                    if int(each_segment.seqnum) == self.segment_sequence:
                        self.dataReceived += each_segment.payload
                        self.segment_sequence += len(each_segment.payload)

                # SENDER GETS ACKNOWLEDGEMENT.
                elif int(each_segment.acknum) != -1:
                    if int(each_segment.acknum) > self.starting_pointer:
                        self.starting_pointer = int(each_segment.acknum)
                        self.timestamp = self.currentIteration

        # Receiver send ACK of accepted accumulated segments.
        if data_sent:
            acknum = str(self.segment_sequence)

            # Display response segment and checksum.
            segmentAck.setAck(acknum)

            # Use the unreliable sendChannel to send the ack packet
            self.sendChannel.send(segmentAck)
            print("Sending ack: ", segmentAck.to_string())