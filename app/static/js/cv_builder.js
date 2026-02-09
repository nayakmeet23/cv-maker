// CV Builder Logic

let cvData = null;
let cvConfig = {
    sections: ['experience', 'education', 'projects', 'skills', 'certifications', 'volunteering'],
    visibility: {
        'experience': true,
        'education': true,
        'projects': true,
        'skills': true,
        'certifications': true,
        'volunteering': true
    },
    template: 'professional' // Default template
};

const sectionLabels = {
    'experience': 'Experience',
    'education': 'Education',
    'projects': 'Projects',
    'skills': 'Skills',
    'certifications': 'Certifications',
    'volunteering': 'Volunteering'
};

// NOTE: initBuilder() is called from cv_builder.html after auth check

async function initBuilder() {
    try {
        const token = auth.getToken();
        const response = await fetch('/api/v1/cv-builder/data', {
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });

        if (response.ok) {
            const result = await response.json();
            if (result.success) {
                cvData = result.data;
                renderControls();
                renderPreview();
            } else {
                alert('Failed to load data: ' + result.message);
            }
        } else {
            console.error('Failed to fetch data');
        }
    } catch (error) {
        console.error('Error initializing builder:', error);
    }
}

function renderControls() {
    const container = document.getElementById('sectionList');
    if (!container) return;

    container.innerHTML = '';

    cvConfig.sections.forEach((section, index) => {
        const item = document.createElement('div');
        item.className = 'section-toggle';

        const isVisible = cvConfig.visibility[section];
        const isFirst = index === 0;
        const isLast = index === cvConfig.sections.length - 1;

        item.innerHTML = `
            <div class="section-toggle-left">
                <input type="checkbox" 
                    ${isVisible ? 'checked' : ''} 
                    onchange="toggleSection('${section}')"
                    id="toggle-${section}"
                >
                <label for="toggle-${section}" class="section-toggle-label">${sectionLabels[section]}</label>
            </div>
            <div class="section-controls-right">
                <button class="btn-reorder" 
                    onclick="moveSection('${section}', -1)"
                    ${isFirst ? 'disabled' : ''}
                    title="Move up">
                    ↑
                </button>
                <button class="btn-reorder" 
                    onclick="moveSection('${section}', 1)"
                    ${isLast ? 'disabled' : ''}
                    title="Move down">
                    ↓
                </button>
            </div>
        `;
        container.appendChild(item);
    });
}

function toggleSection(section) {
    cvConfig.visibility[section] = !cvConfig.visibility[section];
    renderControls(); // Re-render to persist state if needed, though checkbox handles itself mostly
    renderPreview();
}

function moveSection(section, direction) {
    const index = cvConfig.sections.indexOf(section);
    if (index === -1) return;

    const newIndex = index + direction;
    if (newIndex < 0 || newIndex >= cvConfig.sections.length) return;

    // Swap
    const temp = cvConfig.sections[newIndex];
    cvConfig.sections[newIndex] = cvConfig.sections[index];
    cvConfig.sections[index] = temp;

    renderControls();
    renderPreview();
}

function renderPreview() {
    const previewContainer = document.getElementById('cvPreview');
    if (!cvData) return;

    // Apply template class
    previewContainer.className = `cv-paper template-${cvConfig.template}`;

    // Start building HTML
    let html = '';

    // Header (Profile)
    if (cvData.profile) {
        const p = cvData.profile;
        const contacts = [
            p.email,
            p.phone,
            p.location,
            p.linkedin_url ? `LinkedIn: ${p.linkedin_url}` : null,
            p.website_url ? `Website: ${p.website_url}` : null
        ].filter(Boolean).join(' • ');

        html += `
            <div class="cv-header">
                <div class="cv-name">${p.full_name || 'Your Name'}</div>
                <div class="cv-contact">${contacts}</div>
            </div>
        `;

        if (p.bio) {
            html += `
                <div class="cv-section">
                    <div class="cv-section-title">Professional Summary</div>
                    <div class="cv-item">${p.bio}</div>
                </div>
            `;
        }
    }

    // Dynamic Sections
    cvConfig.sections.forEach(section => {
        if (!cvConfig.visibility[section]) return;

        // Render specific section logic
        const data = cvData[section];
        if (!data || data.length === 0) return; // Skip empty sections

        html += `<div class="cv-section">
                    <div class="cv-section-title">${sectionLabels[section]}</div>`;

        if (section === 'experience') {
            data.forEach(exp => {
                const date = `${exp.start_date} - ${exp.end_date}`;
                html += `
                    <div class="cv-item">
                        <div class="cv-item-header">
                            <span>${exp.role} at ${exp.company}</span>
                            <span>${exp.location}</span>
                        </div>
                        <div class="cv-item-sub">
                            <span></span>
                            <span>${date}</span>
                        </div>
                        ${exp.summary ? `<div style="margin-bottom:4px;">${exp.summary}</div>` : ''}
                        ${renderBullets(exp.description_bullets)}
                    </div>
                `;
            });
        } else if (section === 'projects') {
            data.forEach(proj => {
                let meta = [];
                if (proj.link) meta.push(proj.link);
                if (proj.technologies) meta.push(proj.technologies);

                html += `
                    <div class="cv-item">
                        <div class="cv-item-header">
                            <span>${proj.title} ${proj.role ? `- ${proj.role}` : ''}</span>
                        </div>
                        ${meta.length ? `<div class="cv-item-sub">${meta.join(' | ')}</div>` : ''}
                        ${proj.description ? `<div>${proj.description}</div>` : ''}
                        ${renderBullets(proj.highlights)}
                    </div>
                `;
            });
        } else if (section === 'education') {
            data.forEach(edu => {
                html += `
                    <div class="cv-item">
                        <div class="cv-item-header">
                            <span>${edu.institution}</span>
                            <span>${edu.location}</span>
                        </div>
                        <div class="cv-item-sub">
                            <span>${edu.degree} in ${edu.field_of_study}</span>
                            <span>${edu.start_year} - ${edu.end_year}</span>
                        </div>
                        ${edu.grade ? `<div>Grade: ${edu.grade}</div>` : ''}
                    </div>
                `;
            });
        } else if (section === 'skills') {
            // Group skills
            const groups = {};
            data.forEach(s => {
                const cat = s.category || 'Other';
                if (!groups[cat]) groups[cat] = [];
                groups[cat].push(s.name);
            });

            Object.keys(groups).forEach(cat => {
                html += `<div><b>${cat}:</b> ${groups[cat].join(', ')}</div>`;
            });
        } else if (section === 'certifications') {
            data.forEach(cert => {
                html += `
                    <div class="cv-item">
                        <b>${cert.name}</b> - ${cert.issuer} (${cert.date})
                    </div>
                `;
            });
        } else if (section === 'volunteering') {
            data.forEach(vol => {
                const date = `${vol.start_date} - ${vol.end_date}`;
                html += `
                    <div class="cv-item">
                        <div class="cv-item-header">
                            <span>${vol.role} at ${vol.organization}</span>
                            <span>${date}</span>
                        </div>
                         ${vol.summary ? `<div>${vol.summary}</div>` : ''}
                        ${renderBullets(vol.bullets)}
                    </div>
                `;
            });
        }

        html += `</div>`;
    });

    previewContainer.innerHTML = html;
}

function renderBullets(bullets) {
    if (!bullets || bullets.length === 0) return '';
    return `<ul class="cv-bullets">
        ${bullets.map(b => `<li>${b}</li>`).join('')}
    </ul>`;
}

async function generatePDF() {
    if (!cvData) return;

    // Construct the payload based on current config
    const payload = {
        profile: cvData.profile,
        sections: cvConfig.sections.filter(s => cvConfig.visibility[s]),
        // Include filtered data chunks
        experience: cvConfig.visibility.experience ? cvData.experience : [],
        education: cvConfig.visibility.education ? cvData.education : [],
        projects: cvConfig.visibility.projects ? cvData.projects : [],
        skills: cvConfig.visibility.skills ? cvData.skills : [],
        certifications: cvConfig.visibility.certifications ? cvData.certifications : [],
        volunteering: cvConfig.visibility.volunteering ? cvData.volunteering : [],
        template: cvConfig.template
    };

    const btn = document.getElementById('export-pdf-btn');
    if (!btn) {
        alert('Export button not found');
        return;
    }
    const originalText = btn.innerText;
    btn.disabled = true;
    btn.innerText = 'Generating...';

    try {
        const token = auth.getToken();
        const response = await fetch('/api/v1/cv-builder/generate-pdf', {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${token}`,
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(payload)
        });

        if (response.ok) {
            const blob = await response.blob();
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `resume_${new Date().getTime()}.pdf`;
            document.body.appendChild(a);
            a.click();
            window.URL.revokeObjectURL(url);
            a.remove();
        } else {
            alert('Failed to generate PDF');
        }
    } catch (error) {
        console.error('Export failed:', error);
        alert('Export failed due to an error');
    } finally {
        btn.disabled = false;
        btn.innerText = originalText;
    }
}

// Template Selection Logic
function selectTemplate(templateName) {
    cvConfig.template = templateName;

    // Update active card in modal
    document.querySelectorAll('.template-card').forEach(card => {
        card.classList.remove('active');
    });
    const activeCard = document.getElementById(`card-${templateName}`);
    if (activeCard) {
        activeCard.classList.add('active');
    }

    // Re-render preview with new template
    renderPreview();

    // Close modal (optional, maybe user wants to try multiple)
    // closeTemplatesPanel(); 
}
