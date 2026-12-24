package example.corvane.driver;

import android.content.ContentValues;
import android.content.Context;
import android.database.Cursor;
import android.database.sqlite.SQLiteDatabase;
import android.database.sqlite.SQLiteOpenHelper;
import org.json.JSONArray;
import org.json.JSONObject;

/** Stops on the phone, for places without a network. */
class StopsDb extends SQLiteOpenHelper {
    static final String[] COLS = {"ref", "day", "name", "address",
        "note", "lat", "lon"};

    StopsDb(Context context) { super(context, "stops.db", null, 1); }

    @Override public void onCreate(SQLiteDatabase db) {
        db.execSQL("CREATE TABLE stops (ref TEXT PRIMARY KEY, day TEXT, "
            + "name TEXT, address TEXT, note TEXT, "
            + "lat REAL, lon REAL)");
    }

    @Override public void onUpgrade(SQLiteDatabase db, int a, int b) {}

    void keep(JSONArray stops) throws Exception {
        SQLiteDatabase db = getWritableDatabase();
        db.delete("stops", null, null);    // only today's stops stay
        for (int i = 0; i < stops.length(); i++) {
            JSONObject s = stops.getJSONObject(i);
            ContentValues v = new ContentValues();
            for (String c : COLS) v.put(c, s.getString(c));
            db.replace("stops", null, v);
        }
    }

    Cursor read(String where) {
        return getReadableDatabase().query("stops", COLS, where, null, null,
            null, "day DESC, ref");
    }
}
