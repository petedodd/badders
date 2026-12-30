-- Opens the Python game in a floating terminal window.
local M = {}

M.programs = { "match", "practice", "look", "lab" }

-- The top folder of this repo, so the game runs from here without being installed
local root = vim.fn.fnamemodify(debug.getinfo(1, "S").source:sub(2), ":p:h:h")

function M.play(program)
  if vim.fn.executable("python3") == 0 then
    vim.notify("Badders needs python3", vim.log.levels.ERROR)
    return
  end
  local width = math.floor(vim.o.columns * 0.9)
  local height = math.floor(vim.o.lines * 0.85)
  local buf = vim.api.nvim_create_buf(false, true)
  local win = vim.api.nvim_open_win(buf, true, {
    relative = "editor",
    style = "minimal",
    border = "rounded",
    title = " Badders ",
    width = width,
    height = height,
    col = math.floor((vim.o.columns - width) / 2),
    row = math.max(0, math.floor((vim.o.lines - height) / 2) - 1),
  })
  vim.bo[buf].bufhidden = "wipe"
  vim.fn.jobstart({ "python3", "-m", "badders", program or "match" }, {
    term = true,
    cwd = root,
    on_exit = function(_, code)
      -- After a crash, leave the window open so the error can be read
      if code == 0 and vim.api.nvim_win_is_valid(win) then vim.api.nvim_win_close(win, true) end
    end,
  })
  vim.cmd.startinsert()
end

return M
