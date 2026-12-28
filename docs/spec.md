# Spec

## Problem
<!-- Who is this for, and what goes wrong for them today? 2-3 sentences. -->

## What it does
<!-- 3-6 bullets, each something a user can do or see. -->

## What it does not do
<!-- At least 3 things you're deliberately leaving out of v1. -->

## Rules
<!-- What counts as "down"? One failed check or several? Which status codes?
     How long before a timeout? When does an alert send, and when does it not? -->

| Current State | Event | Guard | Next State | Action |
| ------------- | ----- | ----- | ---------- | ------ |
| UNKNOWN       | Success | Always | HEALTHY    | —      |
| UNKNOWN       | Failure | Consecutive failures including this check < configured failure threshold | DEGRADING | — |
| UNKNOWN       | Failure | Consecutive failures including this check ≥ configured failure threshold | DOWN | TBD |

## Data model
<!-- Tables, columns, types, and how they relate. -->

## API
<!-- Method, path, request, response, and errors for each endpoint. -->
