"""
Twilio webhook and WebSocket routes for voice agent.
"""

from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Request, Depends
from fastapi.responses import Response
from sqlalchemy.orm import Session
from datetime import datetime
import json
import base64

from app.core.database import get_db
from app.core.logging import get_logger
from app.models.business import BusinessProfile, CallSession
from app.services.pipecat_service import pipecat_service

logger = get_logger(__name__)
router = APIRouter(prefix="/twilio", tags=["twilio"])


@router.post("/webhook")
async def twilio_voice_webhook(request: Request, db: Session = Depends(get_db)):
    """
    Twilio webhook endpoint for incoming calls.
    Returns TwiML to redirect to WebSocket stream.

    Twilio sends form data with:
    - CallSid: Unique call identifier
    - From: Caller's phone number
    - To: Called phone number (your Twilio number)
    """
    try:
        # Parse form data
        form_data = await request.form()
        call_sid = form_data.get("CallSid")
        from_number = form_data.get("From")
        to_number = form_data.get("To")

        logger.info(
            f"Incoming call",
            extra={"call_sid": call_sid, "from": from_number, "to": to_number},
        )

        # Find business profile by phone number
        business_profile = (
            db.query(BusinessProfile).filter(BusinessProfile.phone_number == to_number).first()
        )

        if not business_profile or not business_profile.active:
            logger.warning(f"No active business profile for number: {to_number}")
            # Return error TwiML
            twiml = """<?xml version="1.0" encoding="UTF-8"?>
<Response>
    <Say language="fr-FR">Désolé, ce service n'est pas disponible actuellement.</Say>
    <Hangup/>
</Response>"""
            return Response(content=twiml, media_type="application/xml")

        # Create call session in database
        call_session = CallSession(
            call_sid=call_sid,
            business_id=business_profile.id,
            caller_number=from_number,
            recipient_number=to_number,
            status="initiated",
        )
        db.add(call_session)
        db.commit()

        # Get WebSocket URL (use request host)
        ws_protocol = "wss" if request.url.scheme == "https" else "ws"
        ws_url = f"{ws_protocol}://{request.url.netloc}/twilio/stream?call_sid={call_sid}"

        # Return TwiML to connect to WebSocket
        twiml = f"""<?xml version="1.0" encoding="UTF-8"?>
<Response>
    <Say language="fr-FR">Veuillez patienter, je vous connecte.</Say>
    <Connect>
        <Stream url="{ws_url}">
            <Parameter name="business_id" value="{business_profile.id}"/>
        </Stream>
    </Connect>
</Response>"""

        logger.info(
            f"Returning TwiML with WebSocket URL",
            extra={"call_sid": call_sid, "ws_url": ws_url},
        )

        return Response(content=twiml, media_type="application/xml")

    except Exception as e:
        logger.error(f"Error in webhook: {e}", exc_info=True)
        twiml = """<?xml version="1.0" encoding="UTF-8"?>
<Response>
    <Say language="fr-FR">Une erreur est survenue. Veuillez réessayer.</Say>
    <Hangup/>
</Response>"""
        return Response(content=twiml, media_type="application/xml")


@router.websocket("/stream")
async def twilio_media_stream(websocket: WebSocket, call_sid: str, db: Session = Depends(get_db)):
    """
    WebSocket endpoint for Twilio Media Streams.
    Handles real-time bidirectional audio streaming.

    Twilio Media Streams protocol:
    - connected: Initial connection message
    - start: Stream metadata
    - media: Audio packets (base64-encoded μ-law, 8kHz)
    - stop: Stream ended
    """
    await websocket.accept()

    logger.info(f"WebSocket connection established", extra={"call_sid": call_sid})

    pipeline = None

    try:
        # Get call session from database
        call_session = db.query(CallSession).filter(CallSession.call_sid == call_sid).first()

        if not call_session:
            logger.error(f"Call session not found: {call_sid}")
            await websocket.close()
            return

        # Get business profile
        business_profile = (
            db.query(BusinessProfile).filter(BusinessProfile.id == call_session.business_id).first()
        )

        if not business_profile:
            logger.error(f"Business profile not found for call: {call_sid}")
            await websocket.close()
            return

        # Create voice agent pipeline
        pipeline = await pipecat_service.create_pipeline(business_profile, call_sid)

        # Update call status
        call_session.status = "in-progress"
        db.commit()

        # Send initial greeting
        greeting_text = await pipeline.start_greeting()
        greeting_audio = await pipeline.synthesize_speech(greeting_text)

        # Send greeting audio to Twilio
        # Convert to base64 μ-law for Twilio
        greeting_b64 = base64.b64encode(greeting_audio).decode("utf-8")

        await websocket.send_json(
            {
                "event": "media",
                "streamSid": call_sid,
                "media": {"payload": greeting_b64},
            }
        )

        # Main message loop
        while True:
            message = await websocket.receive_text()
            data = json.loads(message)

            event = data.get("event")

            if event == "connected":
                logger.info(f"Twilio stream connected", extra={"call_sid": call_sid})

            elif event == "start":
                stream_sid = data.get("streamSid")
                logger.info(
                    f"Stream started",
                    extra={"call_sid": call_sid, "stream_sid": stream_sid},
                )

            elif event == "media":
                # Receive audio from user
                payload = data["media"]["payload"]
                audio_chunk = base64.b64decode(payload)

                # Process audio through pipeline
                await pipeline.process_audio_stream(audio_chunk)

                # In production, implement real STT here
                # For MVP, we can simulate with pre-defined triggers

            elif event == "stop":
                logger.info(f"Stream stopped", extra={"call_sid": call_sid})
                break

    except WebSocketDisconnect:
        logger.info(f"WebSocket disconnected", extra={"call_sid": call_sid})

    except Exception as e:
        logger.error(f"Error in WebSocket stream: {e}", exc_info=True)

    finally:
        # Cleanup
        if pipeline:
            await pipecat_service.remove_pipeline(call_sid)

        # Update call session
        call_session = db.query(CallSession).filter(CallSession.call_sid == call_sid).first()
        if call_session:
            call_session.status = "completed"
            call_session.ended_at = datetime.utcnow()
            db.commit()

        logger.info(f"Call session ended", extra={"call_sid": call_sid})


@router.post("/voice-input")
async def process_voice_input(request: Request, db: Session = Depends(get_db)):
    """
    Alternative endpoint for processing voice input via HTTP.
    Used for testing or alternative Twilio configurations.
    """
    try:
        data = await request.json()
        call_sid = data.get("call_sid")
        user_text = data.get("text")

        logger.info(f"Processing voice input", extra={"call_sid": call_sid, "text": user_text})

        # Get pipeline
        pipeline = await pipecat_service.get_pipeline(call_sid)

        if not pipeline:
            return {"error": "Pipeline not found"}, 404

        # Process input through pipeline
        audio_response = await pipeline.process_user_input(user_text)

        # Return base64-encoded audio
        audio_b64 = base64.b64encode(audio_response).decode("utf-8")

        return {"audio": audio_b64, "format": "mp3"}

    except Exception as e:
        logger.error(f"Error processing voice input: {e}")
        return {"error": "Internal server error"}, 500
