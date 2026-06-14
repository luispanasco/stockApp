// Type declarations for CSS imports used by the Expo template (NativeWind/web).
declare module '*.css';

declare module '*.module.css' {
  const classes: { readonly [key: string]: string };
  export default classes;
}
