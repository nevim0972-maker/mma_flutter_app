import 'package:flutter/material.dart';
import 'package:mobile_scanner/mobile_scanner.dart';

class BarcodeScannerPage extends StatefulWidget {
  final List<Map<String, dynamic>> products;

  const BarcodeScannerPage({super.key, required this.products});

  @override
  State<BarcodeScannerPage> createState() => _BarcodeScannerPageState();
}

class _BarcodeScannerPageState extends State<BarcodeScannerPage> {
  final MobileScannerController _controller = MobileScannerController(
    formats: [
      BarcodeFormat.ean8,
      BarcodeFormat.ean13,
      BarcodeFormat.upcA,
      BarcodeFormat.upcE,
      BarcodeFormat.code39,
      BarcodeFormat.code93,
      BarcodeFormat.code128,
      BarcodeFormat.itf,
      BarcodeFormat.codabar,
    ],
  );
  String? _lastScanned;

  void _onDetect(BarcodeCapture barcodeCapture) {
    if (barcodeCapture.barcodes.isEmpty) {
      return;
    }

    final barcode = barcodeCapture.barcodes.first;
    final rawValue = barcode.rawValue;
    if (rawValue == null || rawValue.isEmpty) {
      return;
    }

    if (_lastScanned == rawValue) {
      return;
    }
    _lastScanned = rawValue;

    final matchedProduct = widget.products.firstWhere(
      (product) => product['ean']?.toString() == rawValue,
      orElse: () => {},
    );

    if (matchedProduct.isNotEmpty) {
      Navigator.of(context).pop(matchedProduct);
    } else {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Čárový kód nebyl rozpoznán v databázi.')),
      );
    }
  }

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Skenování čárového kódu'),
      ),
      body: Stack(
        children: [
          MobileScanner(
            controller: _controller,
            onDetect: _onDetect,
          ),
          Align(
            alignment: Alignment.bottomCenter,
            child: Container(
              width: double.infinity,
              color: Colors.black54,
              padding: const EdgeInsets.all(12),
              child: const Text(
                'Nasměrujte fotoaparát na čárový kód. Stiskněte systémové tlačítko zpět pro návrat.',
                style: TextStyle(color: Colors.white),
                textAlign: TextAlign.center,
              ),
            ),
          ),
        ],
      ),
    );
  }
}
