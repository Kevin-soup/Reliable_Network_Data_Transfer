# Reliable Data Transmission (RDT) Protocol Simulation

A custom reliable data transfer protocol implemented in Python that
ensures correct, in-order delivery of data over an unreliable
communication channel.

This project simulates transport-layer reliability mechanisms inspired
by Go-Back-N and Selective Repeat. It demonstrates sliding window flow
control, retransmission logic, timeout handling, and cumulative
acknowledgments.

The implementation guarantees complete and ordered delivery even when
the underlying channel introduces packet loss, corruption, delay, or
reordering.

## Overview

This RDT layer operates between an application layer and a simulated
unreliable channel.

The protocol ensures:

-   Reliable delivery
-   In-order delivery
-   Loss recovery
-   Flow control
-   Timeout-based retransmission
-   Checksum validation

The design models core transport-layer principles similar to TCP but at
a simplified, educational level.

## Protocol Capabilities

-   Sliding window transmission
-   Configurable window size
-   Fixed-size data segmentation
-   Cumulative acknowledgments
-   Timeout detection and retransmission
-   Checksum-based corruption detection
-   Out-of-order buffering at receiver
-   In-order reassembly at destination

## System Architecture

Application Layer \| v RDTLayer \| v Unreliable Channel

### Components

-   RDTLayer.py\
    Core reliable transfer logic, sender and receiver state management,
    window tracking, and timeout handling.

-   Segment.py\
    Defines packet structure including sequence numbers, acknowledgment
    numbers, and checksum validation.

-   Channel.py\
    Simulates unreliable transmission and may introduce packet loss,
    corruption, reordering, or delay.

-   main.py\
    Simulation driver.

## Sender Responsibilities

-   Break data into fixed-size segments
-   Assign sequence numbers
-   Maintain sliding window
-   Track unacknowledged segments
-   Detect timeouts
-   Retransmit lost segments
-   Slide window upon valid ACK reception

## Receiver Responsibilities

-   Validate checksum
-   Discard corrupted segments
-   Buffer out-of-order segments
-   Deliver only in-order data
-   Send cumulative acknowledgments

## Sliding Window Mechanism

-   Only segments within the window may be sent
-   Window advances when acknowledgments are received
-   Prevents overwhelming the receiver
-   Enables pipelined transmission

## Timeout and Retransmission

-   Each segment is tracked using an iteration-based timeout model
-   If acknowledgment is not received within timeout threshold, the
    segment is retransmitted
-   Ensures recovery from packet loss

## Reliability Guarantees

Despite unreliable channel behavior, the protocol guarantees:

-   No data corruption delivered to application
-   No missing data
-   No out-of-order delivery

## Example

Original message:

HelloWorldThisIsATestMessage

Even if the channel drops, corrupts, or reorders packets, the receiver
reconstructs the original message correctly.

## Skills Demonstrated

-   Transport-layer protocol design
-   Sliding window algorithms
-   Reliable data transfer logic
-   State machine implementation
-   Error detection using checksums
-   Debugging distributed systems behavior
-   Clean modular Python architecture

## How to Run

python rdt_main.py

Simulation parameters such as data length per segment, flow control
window size, and channel reliability characteristics can be adjusted
within the source files.

