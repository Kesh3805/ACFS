# Contributing to ACFS

Thank you for your interest in contributing to the AI Content Forensics Suite (ACFS)! This document provides guidelines for contributing to the project.

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [Development Setup](#development-setup)
- [How to Contribute](#how-to-contribute)
- [Coding Standards](#coding-standards)
- [Testing Guidelines](#testing-guidelines)
- [Documentation](#documentation)
- [Pull Request Process](#pull-request-process)
- [Issue Reporting](#issue-reporting)

---

## Code of Conduct

### Our Pledge

We are committed to providing a welcoming and inclusive environment for all contributors, regardless of:
- Experience level
- Background
- Identity
- Nationality

### Expected Behavior

- Be respectful and considerate
- Use welcoming and inclusive language
- Accept constructive criticism gracefully
- Focus on what's best for the community
- Show empathy towards other contributors

### Unacceptable Behavior

- Harassment or discriminatory comments
- Personal attacks
- Trolling or insulting remarks
- Publishing others' private information
- Other unprofessional conduct

---

## Getting Started

### Prerequisites

- Python 3.10+
- Git
- Basic understanding of:
  - Machine Learning (PyTorch, Transformers)
  - Web Development (FastAPI, Streamlit)
  - Software Engineering principles

### First Time Setup

1. **Fork the Repository**
   ```bash
   # Fork on GitHub, then clone your fork
   git clone https://github.com/YOUR_USERNAME/acfs.git
   cd acfs
   ```

2. **Create Virtual Environment**
   ```powershell
   python -m venv venv
   .\venv\Scripts\activate
   ```

3. **Install Dependencies**
   ```powershell
   pip install -r requirements.txt
   pip install -r requirements-dev.txt  # Development dependencies
   ```

4. **Run Setup**
   ```powershell
   python setup.py
   ```

5. **Verify Installation**
   ```powershell
   pytest tests/ -v
   ```

---

## Development Setup

### Branch Strategy

- `main` - Production-ready code
- `develop` - Integration branch for features
- `feature/*` - New features
- `bugfix/*` - Bug fixes
- `hotfix/*` - Urgent production fixes

### Create a Feature Branch

```bash
git checkout develop
git pull origin develop
git checkout -b feature/your-feature-name
```

### Development Workflow

1. Make your changes
2. Write/update tests
3. Run tests locally
4. Update documentation
5. Commit with meaningful messages
6. Push and create PR

---

## How to Contribute

### Types of Contributions

#### 1. Bug Reports
- Use GitHub Issues
- Include reproduction steps
- Provide system information
- Attach relevant logs

#### 2. Feature Requests
- Describe the problem it solves
- Explain expected behavior
- Provide use cases
- Suggest implementation (optional)

#### 3. Code Contributions
- Bug fixes
- New features
- Performance improvements
- Code refactoring

#### 4. Documentation
- API documentation
- Tutorials and guides
- Code comments
- Architecture diagrams

#### 5. Testing
- Unit tests
- Integration tests
- Performance tests
- Edge case coverage

---

## Coding Standards

### Python Style Guide

Follow **PEP 8** with these specifics:

#### Imports
```python
# Standard library
import os
import sys
from pathlib import Path

# Third-party
import torch
import numpy as np
from transformers import AutoModel

# Local
from backend.models import ImageDetector
from config.settings import config
```

#### Naming Conventions
```python
# Constants
MAX_FILE_SIZE = 10_000_000

# Classes (PascalCase)
class ImageDetector:
    pass

# Functions/methods (snake_case)
def analyze_image(image_path):
    pass

# Variables (snake_case)
user_input = "text"
model_output = detector.predict(user_input)

# Private (leading underscore)
def _internal_helper():
    pass
```

#### Type Hints
```python
from typing import Dict, List, Optional

def analyze_text(
    text: str,
    max_length: int = 512
) -> Dict[str, float]:
    """
    Analyze text for AI generation
    
    Args:
        text: Input text to analyze
        max_length: Maximum token length
    
    Returns:
        Dictionary with prediction scores
    """
    pass
```

#### Docstrings
Use **Google-style** docstrings:

```python
def complex_function(param1, param2, param3=None):
    """
    Brief description of function.
    
    Longer description with more details about what the function does,
    how it works, and any important considerations.
    
    Args:
        param1 (str): Description of param1
        param2 (int): Description of param2
        param3 (Optional[dict]): Description of param3. Defaults to None.
    
    Returns:
        tuple: A tuple containing:
            - result (float): The computed result
            - metadata (dict): Additional information
    
    Raises:
        ValueError: If param1 is empty
        TypeError: If param2 is not an integer
    
    Example:
        >>> result, meta = complex_function("test", 42)
        >>> print(result)
        0.95
    """
    pass
```

### Code Formatting

Use **Black** for formatting:
```powershell
black backend/ frontend/ training/ tests/
```

### Linting

Use **flake8**:
```powershell
flake8 backend/ frontend/ training/ tests/ --max-line-length=100
```

### Type Checking

Use **mypy**:
```powershell
mypy backend/ --ignore-missing-imports
```

---

## Testing Guidelines

### Test Structure

```
tests/
├── __init__.py
├── conftest.py              # Shared fixtures
├── test_models/
│   ├── test_image_models.py
│   └── test_text_models.py
├── test_forensics/
│   ├── test_image_forensics.py
│   └── test_text_forensics.py
└── test_integration/
    └── test_end_to_end.py
```

### Writing Tests

```python
import pytest
from backend.models import ImageDetector

@pytest.fixture
def detector():
    """Fixture for image detector"""
    config = {'name': 'vit', 'num_labels': 2}
    return ImageDetector(**config)

def test_detector_initialization(detector):
    """Test detector initializes correctly"""
    assert detector is not None
    assert detector.num_labels == 2

def test_detector_prediction(detector):
    """Test detector makes predictions"""
    # Given
    dummy_input = torch.randn(1, 3, 224, 224)
    
    # When
    result = detector.predict(dummy_input)
    
    # Then
    assert 'ai_generated' in result
    assert 0 <= result['ai_generated'] <= 1
```

### Test Coverage

Aim for:
- **Unit tests:** 80%+ coverage
- **Integration tests:** Critical paths
- **Edge cases:** All error conditions

Run coverage:
```powershell
pytest --cov=backend --cov=frontend --cov-report=html
```

### Test Best Practices

1. **Arrange-Act-Assert** pattern
2. **One assertion per test** (when possible)
3. **Descriptive test names**
4. **Use fixtures** for setup
5. **Mock external dependencies**
6. **Test edge cases**

---

## Documentation

### Code Documentation

1. **Module docstrings**
   ```python
   """
   Module for image detection models.
   
   This module provides classes and functions for loading and using
   image detection models (ViT and DeiT).
   """
   ```

2. **Class docstrings**
   ```python
   class ImageDetector:
       """
       Base class for image detection models.
       
       Attributes:
           model_name (str): Name of the model
           num_labels (int): Number of output labels
       """
   ```

3. **Function docstrings** (see above)

### External Documentation

1. **README updates** - For new features
2. **API docs** - For new endpoints
3. **Guides** - For new workflows
4. **Architecture** - For structural changes

### Documentation Style

- Use **Markdown** for all docs
- Include **code examples**
- Add **diagrams** where helpful
- Keep **up-to-date** with code

---

## Pull Request Process

### Before Submitting

1. ✅ Code follows style guide
2. ✅ All tests pass
3. ✅ New tests added
4. ✅ Documentation updated
5. ✅ Commits are clean
6. ✅ Branch is up-to-date

### PR Template

```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Breaking change
- [ ] Documentation update

## Testing
Describe testing done

## Checklist
- [ ] Code follows style guide
- [ ] Self-review completed
- [ ] Comments added
- [ ] Documentation updated
- [ ] Tests added/updated
- [ ] Tests pass locally
- [ ] No new warnings
```

### PR Review Process

1. Automated checks run (tests, linting)
2. Code review by maintainer
3. Address feedback
4. Approval and merge

### Commit Messages

Follow **Conventional Commits**:

```
type(scope): subject

body (optional)

footer (optional)
```

Types:
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation
- `style`: Formatting
- `refactor`: Code restructuring
- `test`: Adding tests
- `chore`: Maintenance

Examples:
```
feat(models): add custom image detector

fix(api): correct image upload size limit

docs(readme): update installation instructions

test(forensics): add ELA edge cases
```

---

## Issue Reporting

### Bug Report Template

```markdown
**Describe the bug**
Clear description of the bug

**To Reproduce**
Steps to reproduce:
1. Go to '...'
2. Click on '....'
3. See error

**Expected behavior**
What you expected to happen

**Screenshots**
If applicable

**Environment:**
 - OS: [e.g., Windows 11]
 - Python version: [e.g., 3.10.5]
 - ACFS version: [e.g., 1.0.0]

**Additional context**
Any other information
```

### Feature Request Template

```markdown
**Is your feature request related to a problem?**
Description of the problem

**Describe the solution you'd like**
Clear description of desired solution

**Describe alternatives considered**
Alternative approaches

**Additional context**
Any other information
```

---

## Development Tips

### Running Local Development

```powershell
# Backend with auto-reload
cd backend
uvicorn main:app --reload

# Frontend with auto-reload
streamlit run frontend/app.py
```

### Debugging

1. **Use Python debugger:**
   ```python
   import pdb; pdb.set_trace()
   ```

2. **VS Code launch.json:**
   ```json
   {
     "name": "FastAPI",
     "type": "python",
     "request": "launch",
     "module": "uvicorn",
     "args": ["backend.main:app", "--reload"]
   }
   ```

3. **Logging:**
   ```python
   import logging
   logger = logging.getLogger(__name__)
   logger.info("Debug message")
   ```

### Performance Profiling

```python
import cProfile
import pstats

profiler = cProfile.Profile()
profiler.enable()

# Your code here

profiler.disable()
stats = pstats.Stats(profiler)
stats.sort_stats('cumulative')
stats.print_stats(10)
```

---

## Release Process

### Version Numbering

Follow **Semantic Versioning** (MAJOR.MINOR.PATCH):
- MAJOR: Breaking changes
- MINOR: New features (backward compatible)
- PATCH: Bug fixes

### Release Checklist

1. Update version in `__init__.py`
2. Update CHANGELOG.md
3. Run full test suite
4. Update documentation
5. Create release branch
6. Tag release
7. Deploy to production

---

## Questions?

- **Technical questions:** Open a GitHub Discussion
- **Bug reports:** Open a GitHub Issue
- **Feature requests:** Open a GitHub Issue
- **Security issues:** Email (not public issues)

---

## Recognition

Contributors will be recognized in:
- CONTRIBUTORS.md file
- Release notes
- Project documentation

---

**Thank you for contributing to ACFS! Together we make AI detection better.** 🎉
