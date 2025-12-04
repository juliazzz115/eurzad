// Global variable to store companies data
let companiesData = [];

// Load and parse CSV file
async function loadCSV() {
    const fileInput = document.getElementById('csvFile');
    const statusDiv = document.getElementById('uploadStatus');

    if (!fileInput.files || fileInput.files.length === 0) {
        showStatus('Пожалуйста, выберите CSV файл', 'error');
        return;
    }

    const file = fileInput.files[0];

    try {
        const text = await file.text();
        companiesData = parseCSV(text);

        if (companiesData.length === 0) {
            showStatus('CSV файл пустой или неправильно отформатирован', 'error');
            return;
        }

        populateCompanyDropdown();
        showStatus(`Успешно загружено ${companiesData.length} компаний`, 'success');

        // Show selection section
        document.getElementById('selectionSection').style.display = 'block';

    } catch (error) {
        showStatus('Ошибка при чтении файла: ' + error.message, 'error');
    }
}

// Parse CSV text
function parseCSV(text) {
    const lines = text.split('\n').filter(line => line.trim());
    if (lines.length < 2) return [];

    const headers = lines[0].split(',').map(h => h.trim());
    const companies = [];

    for (let i = 1; i < lines.length; i++) {
        const values = parseCSVLine(lines[i]);
        if (values.length === headers.length) {
            const company = {};
            headers.forEach((header, index) => {
                company[header] = values[index].trim();
            });
            companies.push(company);
        }
    }

    return companies;
}

// Parse a single CSV line (handles quoted values with commas)
function parseCSVLine(line) {
    const result = [];
    let current = '';
    let inQuotes = false;

    for (let i = 0; i < line.length; i++) {
        const char = line[i];

        if (char === '"') {
            inQuotes = !inQuotes;
        } else if (char === ',' && !inQuotes) {
            result.push(current);
            current = '';
        } else {
            current += char;
        }
    }

    result.push(current);
    return result;
}

// Populate company dropdown
function populateCompanyDropdown() {
    const select = document.getElementById('companySelect');

    // Clear existing options except the first one
    select.innerHTML = '<option value="">-- Выберите компанию --</option>';

    companiesData.forEach((company, index) => {
        const option = document.createElement('option');
        option.value = index;
        option.textContent = company.Nazwa_pelna || company.NIP || `Компания ${index + 1}`;
        select.appendChild(option);
    });
}

// Fill form with company data
function fillCompanyData() {
    const select = document.getElementById('companySelect');
    const selectedIndex = select.value;

    if (selectedIndex === '') {
        clearFormFields();
        return;
    }

    const company = companiesData[selectedIndex];

    // Fill form fields
    document.getElementById('nip').value = company.NIP || '';
    document.getElementById('nazwaPelna').value = company.Nazwa_pelna || '';
    document.getElementById('ulica').value = company.Ulica || '';
    document.getElementById('nrDomu').value = company.Nr_domu || '';
    document.getElementById('nrLokalu').value = company.Nr_lokalu || '';
    document.getElementById('kodPocztowy').value = company.Kod_pocztowy || '';
    document.getElementById('miejscowosc').value = company.Miejscowosc || '';
    document.getElementById('telefon').value = company.Telefon || '';
    document.getElementById('podpisNazwisko').value = company.Podpis_Nazwisko || '';
    document.getElementById('podpisImie').value = company.Podpis_Imie || '';
    document.getElementById('podpisStanowisko').value = company.Podpis_Stanowisko || '';
}

// Clear form fields
function clearFormFields() {
    document.getElementById('nip').value = '';
    document.getElementById('nazwaPelna').value = '';
    document.getElementById('ulica').value = '';
    document.getElementById('nrDomu').value = '';
    document.getElementById('nrLokalu').value = '';
    document.getElementById('kodPocztowy').value = '';
    document.getElementById('miejscowosc').value = '';
    document.getElementById('telefon').value = '';
    document.getElementById('podpisNazwisko').value = '';
    document.getElementById('podpisImie').value = '';
    document.getElementById('podpisStanowisko').value = '';
}

// Clear entire form
function clearForm() {
    if (confirm('Вы уверены, что хотите очистить форму?')) {
        document.getElementById('companySelect').value = '';
        clearFormFields();
    }
}

// Show status message
function showStatus(message, type) {
    const statusDiv = document.getElementById('uploadStatus');
    statusDiv.textContent = message;
    statusDiv.className = 'status-message ' + type;
}

// Download filled PDF
async function downloadFilledPDF() {
    try {
        // Load the template PDF
        const existingPdfBytes = await fetch('template.pdf').then(res => res.arrayBuffer());

        const { PDFDocument, rgb } = PDFLib;
        const pdfDoc = await PDFDocument.load(existingPdfBytes);

        // Get the first page
        const pages = pdfDoc.getPages();
        const firstPage = pages[0];

        // Get form data
        const formData = {
            nip: document.getElementById('nip').value,
            nazwaPelna: document.getElementById('nazwaPelna').value,
            ulica: document.getElementById('ulica').value,
            nrDomu: document.getElementById('nrDomu').value,
            nrLokalu: document.getElementById('nrLokalu').value,
            kodPocztowy: document.getElementById('kodPocztowy').value,
            miejscowosc: document.getElementById('miejscowosc').value,
            telefon: document.getElementById('telefon').value,
            pesel: document.getElementById('pesel').value,
            nazwisko: document.getElementById('nazwisko').value,
            imie: document.getElementById('imie').value,
            podpisNazwisko: document.getElementById('podpisNazwisko').value,
            podpisImie: document.getElementById('podpisImie').value,
            podpisStanowisko: document.getElementById('podpisStanowisko').value
        };

        // Check if PDF has form fields
        const form = pdfDoc.getForm();
        const fields = form.getFields();

        if (fields.length > 0) {
            // If PDF has fillable fields, use them
            console.log('Found', fields.length, 'form fields');

            // Try to fill fields by matching names
            fields.forEach(field => {
                const fieldName = field.getName();
                console.log('Field name:', fieldName);

                try {
                    // Try different field types
                    if (field.constructor.name === 'PDFTextField') {
                        // Match field names with our data
                        if (fieldName.includes('NIP') || fieldName.includes('nip')) {
                            field.setText(formData.nip);
                        } else if (fieldName.includes('nazwa') || fieldName.includes('Nazwa')) {
                            field.setText(formData.nazwaPelna);
                        } else if (fieldName.includes('ulica') || fieldName.includes('Ulica')) {
                            field.setText(formData.ulica);
                        } else if (fieldName.includes('domu')) {
                            field.setText(formData.nrDomu);
                        } else if (fieldName.includes('lokalu')) {
                            field.setText(formData.nrLokalu);
                        } else if (fieldName.includes('pocztowy')) {
                            field.setText(formData.kodPocztowy);
                        } else if (fieldName.includes('miejscow')) {
                            field.setText(formData.miejscowosc);
                        } else if (fieldName.includes('telefon') || fieldName.includes('Telefon')) {
                            field.setText(formData.telefon);
                        } else if (fieldName.includes('PESEL') || fieldName.includes('pesel')) {
                            field.setText(formData.pesel);
                        } else if (fieldName.includes('Nazwisko') && !fieldName.includes('podpis')) {
                            field.setText(formData.nazwisko);
                        } else if (fieldName.includes('Imię') || fieldName.includes('Imie')) {
                            field.setText(formData.imie);
                        }
                    } else if (field.constructor.name === 'PDFCheckBox') {
                        // Handle checkboxes for "Rozszerzony" and "Przyznanie dostępu"
                        if (fieldName.includes('rozszerzony') || fieldName.includes('Rozszerzony')) {
                            field.check();
                        } else if (fieldName.includes('przyznanie') || fieldName.includes('B.1')) {
                            field.check();
                        }
                    }
                } catch (e) {
                    console.warn('Error filling field', fieldName, e);
                }
            });
        } else {
            // If no form fields, overlay text at specific positions
            console.log('No form fields found, using text overlay');

            // Font
            const fontSize = 10;
            const font = await pdfDoc.embedFont(PDFLib.StandardFonts.Helvetica);

            // Approximate positions (you may need to adjust these)
            const { width, height } = firstPage.getSize();

            // NIP (field 2)
            firstPage.drawText(formData.nip, {
                x: 120,
                y: height - 335,
                size: fontSize,
                font: font,
                color: rgb(0, 0, 0),
            });

            // Nazwa pełna (field 3)
            firstPage.drawText(formData.nazwaPelna, {
                x: 120,
                y: height - 365,
                size: fontSize,
                font: font,
                color: rgb(0, 0, 0),
            });

            // Ulica (field 4)
            firstPage.drawText(formData.ulica, {
                x: 120,
                y: height - 395,
                size: fontSize,
                font: font,
                color: rgb(0, 0, 0),
            });

            // Nr domu (field 5)
            firstPage.drawText(formData.nrDomu, {
                x: 350,
                y: height - 395,
                size: fontSize,
                font: font,
                color: rgb(0, 0, 0),
            });

            // Nr lokalu (field 6)
            firstPage.drawText(formData.nrLokalu, {
                x: 450,
                y: height - 395,
                size: fontSize,
                font: font,
                color: rgb(0, 0, 0),
            });

            // Kod pocztowy (field 7)
            firstPage.drawText(formData.kodPocztowy, {
                x: 120,
                y: height - 425,
                size: fontSize,
                font: font,
                color: rgb(0, 0, 0),
            });

            // Miejscowość (field 8)
            firstPage.drawText(formData.miejscowosc, {
                x: 250,
                y: height - 425,
                size: fontSize,
                font: font,
                color: rgb(0, 0, 0),
            });

            // Telefon (field 9)
            firstPage.drawText(formData.telefon, {
                x: 450,
                y: height - 425,
                size: fontSize,
                font: font,
                color: rgb(0, 0, 0),
            });

            // PESEL (field 10)
            firstPage.drawText(formData.pesel, {
                x: 120,
                y: height - 520,
                size: fontSize,
                font: font,
                color: rgb(0, 0, 0),
            });

            // Nazwisko użytkownika (field 11)
            firstPage.drawText(formData.nazwisko, {
                x: 120,
                y: height - 550,
                size: fontSize,
                font: font,
                color: rgb(0, 0, 0),
            });

            // Imię użytkownika (field 12)
            firstPage.drawText(formData.imie, {
                x: 350,
                y: height - 550,
                size: fontSize,
                font: font,
                color: rgb(0, 0, 0),
            });

            // Nazwisko podpisu
            firstPage.drawText(formData.podpisNazwisko, {
                x: 120,
                y: height - 650,
                size: fontSize,
                font: font,
                color: rgb(0, 0, 0),
            });

            // Imię podpisu
            firstPage.drawText(formData.podpisImie, {
                x: 350,
                y: height - 650,
                size: fontSize,
                font: font,
                color: rgb(0, 0, 0),
            });

            // Stanowisko
            if (formData.podpisStanowisko) {
                firstPage.drawText(formData.podpisStanowisko, {
                    x: 120,
                    y: height - 680,
                    size: fontSize,
                    font: font,
                    color: rgb(0, 0, 0),
                });
            }
        }

        // Serialize the PDFDocument to bytes
        const pdfBytes = await pdfDoc.save();

        // Download the PDF
        const blob = new Blob([pdfBytes], { type: 'application/pdf' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `wniosek_${formData.nazwaPelna.replace(/\s+/g, '_')}_${Date.now()}.pdf`;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);

        alert('PDF успешно создан и загружен!');

    } catch (error) {
        console.error('Error generating PDF:', error);
        alert('Ошибка при создании PDF: ' + error.message);
    }
}
