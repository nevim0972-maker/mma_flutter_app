import 'package:flutter/material.dart';

import 'package:http/http.dart' as http;
import 'dart:convert'; // Pro rozkódování JSONu

import 'connected_page.dart';

class IpEntryPage extends StatefulWidget {
  const IpEntryPage({super.key});

  @override
  State<IpEntryPage> createState() => _IpEntryPageState();
}

class _IpEntryPageState extends State<IpEntryPage> {
  final _ipController = TextEditingController();

  @override
  void dispose() {
    _ipController.dispose();
    super.dispose();
  }

  //statická IP maliny: 192.168.137.177
  Future<void> _pingRaspberry(String ip) async {
    final uri = Uri.parse('http://$ip:8000/api/ping/');

    try {
      final response = await http.get(uri);
      if (!mounted) return;

      if (response.statusCode == 200) {
        final data = jsonDecode(response.body);
        if (!mounted) return;
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('Spojení navázáno: ${data['message']}')),
        );
        Navigator.of(context).pushReplacement(
          MaterialPageRoute(
            builder: (context) => ConnectedPage(serverIp: ip),
          ),
        );
      } else {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('Chyba serveru: ${response.statusCode}')),
        );
      }
    } catch (e) {
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Nelze se připojit k serveru: $e')),
      );
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Adresa serveru'),
      ),
      body: SafeArea(
        child: Center(
          child: Padding(
            padding: const EdgeInsets.symmetric(horizontal: 24),
            child: Column(
              mainAxisSize: MainAxisSize.min,
              children: [
                TextField(
                  controller: _ipController,
                  keyboardType: TextInputType.url,
                  decoration: const InputDecoration(
                    labelText: 'IP adresa nebo URL',
                    hintText: 'např. 192.168.0.100',
                    border: OutlineInputBorder(),
                  ),
                ),
                const SizedBox(height: 16),
                SizedBox(
                  width: double.infinity,
                  child: FilledButton(
                    onPressed: () {
                      final ip = _ipController.text.trim();
                      if (ip.isEmpty) {
                        ScaffoldMessenger.of(context).showSnackBar(
                          const SnackBar(content: Text('Zadejte prosím IP adresu nebo URL.')),
                        );
                        return;
                      }
                      _pingRaspberry(ip);
                    },
                    child: const Text('Připojit se'),
                  ),
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }
}

