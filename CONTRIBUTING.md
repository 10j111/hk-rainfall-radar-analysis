# Contributing to Hong Kong Rainfall Analysis Project

Thank you for your interest in contributing to this project! This document provides guidelines for contributions.

## 🎯 Types of Contributions

We welcome several types of contributions:

### 🐛 Bug Reports
- Use the GitHub issue tracker
- Include system information (OS, Python version)
- Provide minimal reproducible example
- Include error messages and stack traces

### 🚀 Feature Requests  
- Search existing issues first
- Describe the use case clearly
- Explain why the feature would be valuable
- Consider implementation complexity

### 💻 Code Contributions
- Fork the repository
- Create a feature branch
- Follow existing code style
- Add tests for new functionality
- Update documentation as needed

### 📚 Documentation
- Fix typos and grammatical errors
- Improve existing explanations
- Add examples and tutorials
- Translate documentation

## 🛠️ Development Setup

1. **Fork and clone:**
   ```bash
   git clone https://github.com/your-username/hk-rainfall-radar-analysis.git
   cd hk-rainfall-radar-analysis
   ```

2. **Create virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # or venv\Scripts\activate on Windows
   ```

3. **Install development dependencies:**
   ```bash
   pip install -r requirements.txt
   pip install -r requirements-dev.txt  # if available
   ```

4. **Run tests:**
   ```bash
   python -m pytest tests/
   ```

## 📋 Code Style Guidelines

### Python Style
- Follow PEP 8 style guidelines
- Use meaningful variable and function names
- Add docstrings for all public functions
- Maximum line length: 88 characters
- Use type hints where appropriate

### Documentation
- Use clear, concise language
- Include code examples where helpful
- Update README.md for significant changes
- Document breaking changes

### Commit Messages
- Use clear, descriptive commit messages
- Start with a verb in present tense
- Keep first line under 50 characters
- Add detailed explanation if needed

Examples:
```
✅ Good:
Add seasonal color interpolation feature
Fix radar animation frame timing issue
Update documentation for new API endpoints

❌ Avoid:
fix bug
update stuff
changes
```

## 🧪 Testing Guidelines

### Writing Tests
- Add tests for all new functionality
- Use descriptive test names
- Test both happy path and error cases
- Mock external dependencies (APIs, file system)

### Running Tests
```bash
# Run all tests
python -m pytest

# Run specific test file
python -m pytest tests/test_radar_visualization.py

# Run with coverage
python -m pytest --cov=src tests/
```

## 📦 Pull Request Process

1. **Create a branch:**
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. **Make your changes:**
   - Write clear, focused commits
   - Add tests for new functionality
   - Update documentation as needed

3. **Test your changes:**
   ```bash
   python -m pytest
   python notebooks/elegant_radar_visualization.py
   ```

4. **Submit pull request:**
   - Use a clear, descriptive title
   - Reference any related issues
   - Describe changes made
   - Include screenshots for UI changes

### Pull Request Checklist
- [ ] Tests pass locally
- [ ] Code follows project style guidelines
- [ ] Documentation updated (if applicable)
- [ ] Commit messages are clear
- [ ] PR description explains the changes
- [ ] No merge conflicts with main branch

## 🏷️ Issue Labels

We use these labels to categorize issues:

- `bug` - Something isn't working correctly
- `enhancement` - New feature or improvement
- `documentation` - Documentation needs improvement  
- `good first issue` - Good for newcomers
- `help wanted` - Extra attention needed
- `question` - Further information requested
- `radar-visualization` - Related to radar chart features
- `data-processing` - Data cleaning/analysis features
- `performance` - Performance improvements

## 🚀 Feature Development Workflow

### Planning Phase
1. Check existing issues and discussions
2. Create issue to discuss the feature
3. Get feedback from maintainers
4. Plan implementation approach

### Development Phase
1. Create feature branch
2. Implement feature incrementally
3. Add comprehensive tests
4. Update documentation
5. Test with sample data

### Review Phase
1. Submit pull request
2. Address review feedback
3. Update based on suggestions
4. Ensure CI/CD passes

## 🌟 Recognition

Contributors are recognized in several ways:

- Listed in CONTRIBUTORS.md file
- Mentioned in release notes for significant contributions
- GitHub contributor statistics
- Special thanks in documentation

## ❓ Getting Help

If you need help or have questions:

1. **Check Documentation**: README.md, code comments, docstrings
2. **Search Issues**: Someone may have asked similar questions
3. **Create Discussion**: Use GitHub Discussions for general questions
4. **Create Issue**: For bugs or specific problems

## 🎨 Visualization Contributions

Special guidelines for radar visualization improvements:

### Color Schemes
- Maintain accessibility (colorblind-friendly)
- Document color choices and rationale
- Test on different display types
- Provide configuration options

### Animation Features
- Consider performance impact
- Test on different hardware
- Provide optimization options
- Document timing and easing choices

### Data Accuracy
- Verify calculations against known data
- Test with edge cases (missing data, extremes)
- Maintain backward compatibility
- Document data processing steps

## 📋 Code Review Guidelines

### For Reviewers
- Be constructive and respectful
- Focus on code quality and maintainability
- Check for security and performance issues
- Verify tests cover new functionality
- Suggest improvements, don't just criticize

### For Contributors
- Respond to feedback promptly
- Ask questions if feedback is unclear
- Make requested changes thoroughly
- Test changes after addressing feedback
- Thank reviewers for their time

## 🎯 Project Priorities

Current development priorities:

1. **Performance Optimization** - Maintain fast, efficient animations
2. **Data Accuracy** - Ensure correct Hong Kong weather data handling
3. **User Experience** - Keep API simple and intuitive
4. **Documentation** - Maintain clear, comprehensive guides
5. **Compatibility** - Support multiple Python versions and platforms

---

Thank you for contributing to the Hong Kong Rainfall Analysis project! Your help makes this tool better for everyone analyzing Hong Kong weather patterns.

*Questions about contributing? Open an issue or start a discussion!*