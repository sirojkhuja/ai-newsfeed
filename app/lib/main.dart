import 'package:flutter/material.dart';

import 'notify.dart';
import 'theme.dart';
import 'ui/feed_screen.dart';

Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();
  await Notify.init();
  runApp(const SignalApp());
}

class SignalApp extends StatelessWidget {
  const SignalApp({super.key});

  @override
  Widget build(BuildContext context) =>
      MaterialApp(title: 'Signal', theme: signalTheme(), debugShowCheckedModeBanner: false, home: const FeedScreen());
}
