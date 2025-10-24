# Canvas MCP Integration for Students
## Complete Setup Guide for Claude Desktop

**A tool that lets Claude Desktop access your Canvas courses, assignments, and files directly**

---

## What You'll Need

- **Claude Desktop** (the desktop app, not the web version)
- **Python** installed on your computer
- **5-10 minutes** to set up

---

## What This Tool Does

Once set up, you can ask Claude Desktop questions like:
- "What assignments do I have due this week?"
- "Show me the latest announcements from my courses"
- "What files were posted in my AI class recently?"
- "What's my course schedule for today?"

Claude will directly access your Canvas account and give you real-time information!

---

## Step 1: Download the Required File

1. **Download the Canvas MCP script**: `canvas_mcp.py`
   - Save it somewhere you can find it (like your Desktop or Documents folder)
   - **Remember the exact location** - you'll need the full path later

2. **Find the full path to your file:**
   - **On Mac**: Right-click the file, hold Option key, click "Copy as Pathname"
   - **On Windows**: Right-click the file, select "Properties", copy the full path from "Location"
   - **Example paths:**
     - Mac: `/Users/yourname/Desktop/canvas_mcp.py`
     - Windows: `C:\Users\yourname\Desktop\canvas_mcp.py`

---

## Step 2: Get Your Canvas API Key

1. **Log into Canvas**: Go to https://ucsb.instructure.com and sign in

2. **Go to Account Settings**:
   - Click your profile picture (top left)
   - Click "Account"
   - Click "Settings"

3. **Create an API Token**:
   - Scroll down to "Approved Integrations"
   - Click "+ New Access Token"
   - **Purpose**: Enter "Claude Desktop Integration"
   - **Expires**: Leave blank (or set a future date)
   - Click "Generate Token"

4. **Copy Your Token**:
   - **IMPORTANT**: Copy the token immediately - you won't see it again!
   - It looks like: `33343~TueBe2eWh64n279ukNDncYyAmzFaEPhuQa3KBA123jhkjkjkha43729tQ4LnW4UL`
   - Save it in a safe place

---

## Step 3: Install Claude Desktop

1. **Download Claude Desktop**: Go to https://claude.ai/download
2. **Install the app** and sign in with your account
3. **Make sure you're using the desktop app**, not the web version

---

## Step 4: Configure Claude Desktop

### Create or Find Your Configuration File:

The configuration file may not exist by default, so you'll need to create it if it doesn't already exist.

**File Location:**

**On Mac:**
```
~/Library/Application Support/Claude/claude_desktop_config.json
```

**On Windows:**
```
%APPDATA%\Claude\claude_desktop_config.json
```

**On Linux:**
```
~/.config/claude/claude_desktop_config.json
```

### Create/Edit the Configuration File:

1. **Navigate to the directory** (create it if it doesn't exist)
2. **Create or open the file** `claude_desktop_config.json` in any text editor (Notepad, TextEdit, etc.)
3. **Add this code** (replace entire contents if file already exists):

```json
{
  "mcpServers": {
    "canvas": {
      "command": "python3",
      "args": ["PUT_YOUR_FILE_PATH_HERE"],
      "env": {
        "CANVAS_API_URL": "https://ucsb.instructure.com",
        "CANVAS_API_TOKEN": "PUT_YOUR_API_TOKEN_HERE"
      }
    }
  }
}
```

4. **Update the two placeholders:**
   - Replace `PUT_YOUR_FILE_PATH_HERE` with the full path to your `canvas_mcp.py` file
   - Replace `PUT_YOUR_API_TOKEN_HERE` with your Canvas API token

### Example of Completed Configuration:

**Mac Example:**
```json
{
  "mcpServers": {
    "canvas": {
      "command": "python3",
      "args": ["/Users/john/Desktop/canvas_mcp.py"],
      "env": {
        "CANVAS_API_URL": "https://ucsb.instructure.com",
        "CANVAS_API_TOKEN": "33343~TueBe2eWh64n279ukNDncYyAmzFaEPhuQa3KBA123jhkjkjkha43729tQ4LnW4UL"
      }
    }
  }
}
```

**Windows Example:**
```json
{
  "mcpServers": {
    "canvas": {
      "command": "python",
      "args": ["C:\\Users\\john\\Desktop\\canvas_mcp.py"],
      "env": {
        "CANVAS_API_URL": "https://ucsb.instructure.com",
        "CANVAS_API_TOKEN": "33343~TueBe2eWh64n279ukNDncYyAmzFaEPhuQa3KBA123jhkjkjkha43729tQ4LnW4UL"
      }
    }
  }
}
```

5. **Save the file**

---

## Step 5: Test Your Setup

1. **Completely quit Claude Desktop** (don't just close the window)
2. **Reopen Claude Desktop**
3. **Test with a simple question**: "What courses am I enrolled in?"

If it works, Claude will show you a list of your Canvas courses!

---

## Example Questions You Can Ask

Once set up, try asking Claude:

### Course Information:
- "What courses am I taking this semester?"
- "Show me details about my AI class"

### Assignments & Due Dates:
- "What assignments do I have due this week?"
- "What's due in my entrepreneurship course?"
- "Show me all assignments for TMP 464"

### Course Content:
- "What announcements were posted recently?"
- "What files were uploaded to my strategy class?"
- "Show me the modules in my leading tech teams course"

### Planning & Organization:
- "What do I need to prepare for next week?"
- "What's coming up in my courses?"
- "Help me plan my study schedule based on my Canvas assignments"

---

## Troubleshooting

### "Tool execution failed" error:
1. **Check your file path** - Make sure it's exactly right
2. **Check your API token** - Make sure you copied it completely
3. **Restart Claude Desktop** completely
4. **Try `python` instead of `python3`** in the command field

### "Canvas credentials not configured":
- Double-check your API token in the configuration file
- Make sure there are no extra spaces or characters

### "Command not found: python":
- **On Windows**: Change `python3` to `python` in your config
- **On Mac**: Try installing Python from python.org if needed

### Still having issues?
1. **Restart your computer** (clears any caching issues)
2. **Double-check all file paths and tokens**
3. **Make sure you're using Claude Desktop, not the web version**

---

## Security Notes

- **Keep your API token private** - Don't share it with others
- **Your token only accesses your Canvas data** - It can't modify anything
- **You can revoke the token anytime** in Canvas settings if needed
- **This tool only reads Canvas data** - It never writes or changes anything

---

## What This Gives You

With this setup, Claude Desktop becomes your personal Canvas assistant that can:
- Check your course schedules and assignments
- Find recent announcements and updates  
- Help you plan and organize your coursework
- Access course files and materials (where permitted)
- Provide real-time Canvas information without switching apps

**Perfect for staying organized and on top of your coursework!**

---

## Need Help?

If you run into issues:
1. Double-check each step in this guide
2. Make sure all file paths and tokens are correct
3. Try restarting Claude Desktop
4. Ask a classmate who has it working to compare configurations

**Happy studying!**
