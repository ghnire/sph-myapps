# sph-myapps

Persistent personalized application launcher for the Sparknet intranet.

## Overview

sph-myapps is a Plone 6 backend add-on that stores application
preferences for authenticated employees.

Users can maintain an ordered selection of applications.
Preferences are stored against their local Plone user account
and remain available across browsers and devices.

## Architecture

- Plone 6.0.x
- Python 3.12
- PlonePAS member properties
- plone.restapi
- ZODB persistence

Application definitions are managed separately by apps.contenttype.

## Status

Initial development. Not yet ready for production.
