/**
 * ==========================================================================
 * INTERACTION LOGIC & UI EFFECTS
 * Client: Sree Karun Gumma (SAP BODS Data Migration Consultant)
 * ==========================================================================
 */

document.addEventListener('DOMContentLoaded', () => {

  // --- 1. Fixed Header Scroll Effect ---
  const header = document.getElementById('main-header');
  const handleScrollHeader = () => {
    if (window.scrollY > 50) {
      header.classList.add('scrolled');
    } else {
      header.classList.remove('scrolled');
    }
  };
  window.addEventListener('scroll', handleScrollHeader);
  handleScrollHeader(); // Initialize on load


  // --- 2. Mobile Menu Toggle ---
  const menuToggle = document.getElementById('menu-toggle');
  const navMenu = document.getElementById('nav-menu');
  
  if (menuToggle && navMenu) {
    menuToggle.addEventListener('click', () => {
      menuToggle.classList.toggle('open');
      navMenu.classList.toggle('open');
    });

    // Close mobile menu when clicking a link
    const navLinks = navMenu.querySelectorAll('a');
    navLinks.forEach(link => {
      link.addEventListener('click', () => {
        menuToggle.classList.remove('open');
        navMenu.classList.remove('open');
      });
    });
  }


  // --- 3. Experience Table Expandable Accordion ---
  const expRows = document.querySelectorAll('.exp-row');
  
  expRows.forEach((row, index) => {
    const summary = row.querySelector('.exp-row-summary');
    
    // Auto-expand the first experience row on page load for interactive presentation
    if (index === 0) {
      row.classList.add('expanded');
    }
    
    if (summary) {
      summary.addEventListener('click', () => {
        const isCurrentlyExpanded = row.classList.contains('expanded');
        
        // Collapse all other rows
        expRows.forEach(otherRow => {
          otherRow.classList.remove('expanded');
        });
        
        // Toggle the clicked row
        if (!isCurrentlyExpanded) {
          row.classList.add('expanded');
        }
      });
    }
  });


  // --- 4. Scroll Active Navigation Highlights ---
  const sections = document.querySelectorAll('section[id]');
  const navLinks = document.querySelectorAll('.nav-link');
  
  const handleActiveNav = () => {
    const scrollPosition = window.scrollY + 120; // Offset for header trigger
    
    sections.forEach(section => {
      const sectionTop = section.offsetTop;
      const sectionHeight = section.offsetHeight;
      const sectionId = section.getAttribute('id');
      
      if (scrollPosition >= sectionTop && scrollPosition < sectionTop + sectionHeight) {
        navLinks.forEach(link => {
          link.classList.remove('active');
          if (link.getAttribute('href') === `#${sectionId}`) {
            link.classList.add('active');
          }
        });
      }
    });
  };
  window.addEventListener('scroll', handleActiveNav);
  handleActiveNav(); // Initialize on load


  // --- 5. Smooth Scroll Offset Implementation ---
  const allAnchors = document.querySelectorAll('a[href^="#"]');
  allAnchors.forEach(anchor => {
    anchor.addEventListener('click', function(e) {
      const targetId = this.getAttribute('href');
      if (targetId === '#') return;
      
      const targetElement = document.querySelector(targetId);
      if (targetElement) {
        e.preventDefault();
        
        const headerOffset = 80;
        const elementPosition = targetElement.offsetTop;
        const offsetPosition = elementPosition - headerOffset;
        
        window.scrollTo({
          top: offsetPosition,
          behavior: 'smooth'
        });
      }
    });
  });

  // --- 6. Smart Form Submission (Fallback for Local file:/// protocol) ---
  const contactForm = document.getElementById('contact-form');
  if (contactForm) {
    contactForm.addEventListener('submit', function(e) {
      if (window.location.protocol === 'file:') {
        e.preventDefault();
        
        const name = document.getElementById('form-name').value;
        const email = document.getElementById('form-email').value;
        const message = document.getElementById('form-message').value;
        
        const subject = encodeURIComponent("Inquiry from SAP BODS Migration Portfolio");
        const body = encodeURIComponent(`Hello Sree Karun,\n\nI visited your portfolio and would like to get in touch.\n\nName: ${name}\nEmail: ${email}\n\nProject Details:\n${message}`);
        const mailtoUrl = `mailto:reachme.gumma@gmail.com?subject=${subject}&body=${body}`;
        
        alert("FormSubmit requires a web server to process submissions. Since you are viewing this locally as a raw HTML file (file://), we will launch your default email client with your details pre-filled!");
        window.location.href = mailtoUrl;
      }
      // Native FormSubmit POST will execute normally when hosted on http/https!
    });
  }

});
