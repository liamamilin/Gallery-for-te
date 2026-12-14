#!/usr/bin/env python3
"""OpenTelemetry Gallery：Console exporter 初始化。"""
from __future__ import annotations
from opentelemetry import trace, metrics
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor, ConsoleSpanExporter, SimpleSpanProcessor
from opentelemetry.sdk.metrics import MeterProvider
from opentelemetry.sdk.metrics.export import PeriodicExportingMetricReader, ConsoleMetricExporter


def setup_tracer(service: str = "gallery-otel"):
    resource = Resource.create({"service.name": service})
    provider = TracerProvider(resource=resource)
    provider.add_span_processor(SimpleSpanProcessor(ConsoleSpanExporter()))
    trace.set_tracer_provider(provider)
    return trace.get_tracer(service), provider


def setup_meter(service: str = "gallery-otel"):
    resource = Resource.create({"service.name": service})
    reader = PeriodicExportingMetricReader(ConsoleMetricExporter(), export_interval_millis=500)
    provider = MeterProvider(resource=resource, metric_readers=[reader])
    metrics.set_meter_provider(provider)
    return metrics.get_meter(service), provider
