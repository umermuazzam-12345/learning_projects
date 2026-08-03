import { Stack } from 'expo-router';
import { ThemeProvider, useTheme } from '@/context/ThemeContext';

function RootLayoutInner() {
  const { theme, isDark } = useTheme();

  return (
    <Stack
      screenOptions={{
        headerStyle: { backgroundColor: theme.surface },
        headerTintColor: theme.text,
        headerTitleStyle: { fontWeight: '700' },
        contentStyle: { backgroundColor: theme.background },
        headerShadowVisible: false,
        statusBarStyle: isDark ? 'light' : 'dark',
      }}
    >
      <Stack.Screen
        name="index"
        options={{ title: 'RN Essentials', headerShown: false }}
      />
      <Stack.Screen
        name="lessons"
        options={{ headerShown: false }}
      />
    </Stack>
  );
}

export default function RootLayout() {
  return (
    <ThemeProvider>
      <RootLayoutInner />
    </ThemeProvider>
  );
}
