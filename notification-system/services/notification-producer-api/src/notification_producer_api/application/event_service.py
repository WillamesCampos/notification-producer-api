# import uuid
# from datetime import datetime
# from notification_producer_api.domain.events import (
#     EventMetadata,
#     EventPayload,
#     EventType,
#     NotificationEvent,
#     PublishEventRequest,
# )
# from notification_producer_api.infrastructure.kafka_producer import publish_event
# from notification_producer_api.config import logger


# class EventService:
#     """Service layer for event publishing logic."""

#     @staticmethod
#     async def publish_notification_event(request: PublishEventRequest, topic: str) -> NotificationEvent:
#         """
#         Build and publish a notification event to Kafka.
        
#         Args:
#             request: Data of the event to publish
#             topic: Kafka topic to publish the event to
            
#         Returns:
#             NotificationEvent: The created and published event
            
#         Raises:
#             RuntimeError: If the producer is not initialized
#             Exception: Kafka publishing errors
#         """
#         # Build the event metadata
#         metadata = EventMetadata(
#             event_id=str(uuid.uuid4()),
#             event_type=request.event_type,
#             timestamp=datetime.utcnow(),
#             correlation_id=request.correlation_id,
#             user_id=request.user_id,
#         )

#         # Build the payload
#         payload = EventPayload(data=request.payload)

#         # Assemble the full event
#         event = NotificationEvent(metadata=metadata, payload=payload)

#         # Publish to Kafka
#         try:
#             await publish_event(topic=topic, event=event.to_dict())
#             logger.info(
#                 f"Event published successfully",
#                 extra={
#                     "event_id": metadata.event_id,
#                     "event_type": request.event_type.value,
#                     "topic": topic,
#                 }
#             )
#         except Exception as e:
#             logger.error(
#                 f"Failed to publish event",
#                 extra={
#                     "event_id": metadata.event_id,
#                     "event_type": request.event_type.value,
#                     "topic": topic,
#                     "error": str(e),
#                 },
#                 exc_info=True,
#             )
#             raise

#         return event

