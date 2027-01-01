import "./globals.css";

export const metadata = { title: "Talk 2 PDF Agent" };

export default function RootLayout({ children }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
