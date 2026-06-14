import { Platform } from 'react-native';

/**
 * Base URL of the FastAPI backend the app talks to.
 *
 * DEVELOPMENT (no env var set) defaults below:
 *  - Android emulator: the host laptop is reachable at 10.0.2.2 (NOT localhost,
 *    because "localhost" inside the emulator means the emulator itself).
 *  - iOS simulator: localhost works directly.
 *
 * Run the backend so other interfaces can reach it:
 *    uvicorn app.main:app --host 0.0.0.0 --port 8000
 *
 * PRODUCTION / real device: set EXPO_PUBLIC_API_URL (e.g. the deployed AWS https
 * URL, or an ngrok tunnel) and it overrides the dev default. This is the ONE
 * value to change when you deploy.
 */
const DEV_DEFAULT = Platform.select({
  android: 'http://10.0.2.2:8000',
  ios: 'http://localhost:8000',
  default: 'http://localhost:8000',
});

export const API_BASE_URL = process.env.EXPO_PUBLIC_API_URL ?? DEV_DEFAULT;
