interface AppLogoProps {
  size?: number;
}

function AppLogo({ size = 40 }: AppLogoProps) {
  return (
    <img
      src="/local-ai-document-brain-icon.svg"
      alt="Local AI"
      width={size}
      height={size}
      className="app-logo"
    />
  );
}

export default AppLogo;