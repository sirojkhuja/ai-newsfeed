import 'package:flutter/material.dart';

/// Signal palette: Pulse's calm light surfaces, with a violet accent so the two apps never look alike.
class S {
  static const bg = Color(0xFFF5F5FA);
  static const surface = Color(0xFFFFFFFF);
  static const surface2 = Color(0xFFEFEEF7);
  static const line = Color(0xFFE3E2EE);
  static const text = Color(0xFF15131F);
  static const muted = Color(0xFF5D5A70);
  static const faint = Color(0xFF908DA3);
  static const accent = Color(0xFF6D4AFF);
  static const release = Color(0xFFD9772B);

  static const topics = {
    'claude-code': 'Claude Code',
    'anthropic': 'Anthropic',
    'agents': 'Agents',
    'tools': 'Tools',
    'models': 'Models',
    'practices': 'Practices',
    'research': 'Research',
    'other': 'Other',
  };
}

ThemeData signalTheme() {
  const scheme = ColorScheme.light(
      surface: S.surface, primary: S.accent, onSurface: S.text, onPrimary: Colors.white, outlineVariant: S.line);
  final base = ThemeData(useMaterial3: true, colorScheme: scheme, fontFamily: 'Inter');
  return base.copyWith(
    scaffoldBackgroundColor: S.bg,
    textTheme: base.textTheme.apply(bodyColor: S.text, displayColor: S.text),
    appBarTheme: const AppBarTheme(
      backgroundColor: S.bg,
      surfaceTintColor: Colors.transparent,
      elevation: 0,
      titleTextStyle: TextStyle(fontFamily: 'Inter', fontSize: 22, fontWeight: FontWeight.w700, color: S.text),
    ),
    cardTheme: const CardThemeData(
      color: S.surface,
      elevation: 0,
      margin: EdgeInsets.zero,
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.all(Radius.circular(16)), side: BorderSide(color: S.line)),
    ),
    chipTheme: const ChipThemeData(
      backgroundColor: S.surface,
      selectedColor: Color(0x266D4AFF),
      side: BorderSide(color: S.line),
      labelStyle: TextStyle(fontSize: 13, color: S.text),
      shape: StadiumBorder(),
    ),
    snackBarTheme: const SnackBarThemeData(backgroundColor: S.text, contentTextStyle: TextStyle(color: Colors.white)),
  );
}
