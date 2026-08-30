import { NextRequest, NextResponse } from 'next/server';

export async function POST(request: NextRequest) {
  try {
    const body = await request.json();
    const { text } = body;

    if (!text || typeof text !== 'string') {
      return NextResponse.json(
        { error: 'Text is required and must be a string' },
        { status: 400 }
      );
    }

    // Use OpenAI TTS API via fetch
    const response = await fetch('https://api.openai.com/v1/audio/speech', {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${process.env.OPENAI_API_KEY}`,
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        model: 'tts-1',
        voice: 'nova',
        input: text,
        response_format: 'mp3',
      }),
    });

    if (!response.ok) {
      const error = await response.json();
      console.error('[v0] OpenAI TTS Error:', error);
      return NextResponse.json(
        { error: 'Failed to generate speech from OpenAI', status: 'error' },
        { status: response.status }
      );
    }

    // Convert to base64
    const buffer = await response.arrayBuffer();
    const base64 = Buffer.from(buffer).toString('base64');

    return NextResponse.json({
      audio: `data:audio/mp3;base64,${base64}`,
      status: 'success',
    });
  } catch (error) {
    console.error('[v0] TTS API Error:', error);
    return NextResponse.json(
      { error: 'Failed to generate speech', status: 'error' },
      { status: 500 }
    );
  }
}
